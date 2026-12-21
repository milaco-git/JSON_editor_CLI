"""Build and verify a clean portable archive and publish an explicit release file set."""
import argparse
import hashlib
import os
import re
import shutil
import stat
import struct
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

PREFIX = 'JSON_editor_CLI'
MANIFEST = 'installers/windows/resources/portable_manifest.txt'
SEEDS = 'installers/windows/resources/defaults/'
SEED_FILES = ('json_editor_settings.json', 'models_lib/device.json', 'models_lib/models_library.json')
LOGS = ('build.log', 'bundle-build.log', 'msi-validation.log')
CHECKSUMS = 'SHA256SUMS.txt'


def plain(path):
	"""Reject symbolic links and Windows reparse points, including ancestors."""
	for entry in (path, *path.parents):
		try: info = entry.lstat()
		except FileNotFoundError: continue
		if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
			raise ValueError(f'Reparse point or symbolic link refused: {entry}')
	return path


def manifest_paths(root):
	"""The version-controlled manifest is explicit; never harvest a working tree."""
	manifest = plain(root/MANIFEST)
	entries = [line.strip() for line in manifest.read_text(encoding='utf-8-sig').splitlines() if line.strip() and not line.startswith('#')]
	if len(entries) != len(set(entries)) or len(entries) != len({p.casefold() for p in entries}):
		raise ValueError('Duplicate portable manifest entry.')
	for entry in entries:
		path = PurePosixPath(entry)
		if path.is_absolute() or path.as_posix() != entry or not path.parts or '..' in path.parts or '\\' in entry or ':' in entry or any(p in ('.git', '__pycache__', 'output', 'build', '.venv') for p in path.parts):
			raise ValueError(f'Unsafe portable manifest entry: {entry}')
		if entry == 'json_editor_settings.json' or path.parts[0] == 'models_lib':
			raise ValueError('Portable personal data must be sourced only from the clean seeds.')
		if not plain(root/entry).is_file(): raise FileNotFoundError(entry)
	if MANIFEST not in entries or 'LICENSE' not in entries or any(SEEDS+p not in entries for p in SEED_FILES):
		raise ValueError('Portable manifest lacks required distribution resources.')
	return entries


def archive_sources(root):
	result = {p: root/p for p in manifest_paths(root)}
	result.update({p: root/(SEEDS+p) for p in SEED_FILES})
	return result


def verify_portable(archive, sources):
	with zipfile.ZipFile(archive) as z:
		expected = {f'{PREFIX}/{p}' for p in sources}
		if len(z.namelist()) != len(expected) or set(z.namelist()) != expected or z.testzip() is not None:
			raise ValueError('Portable ZIP file list or CRC verification failed.')
		for name, source in sources.items():
			if z.read(f'{PREFIX}/{name}') != plain(source).read_bytes(): raise ValueError(f'Portable ZIP content mismatch: {name}')


def create_portable(root, archive):
	"""Use clean defaults even if the developer's portable library was edited."""
	sources = archive_sources(root)
	with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
		for name, source in sorted(sources.items()):
			entry = zipfile.ZipInfo(f'{PREFIX}/{name}', (2026, 1, 1, 0, 0, 0))
			entry.compress_type = zipfile.ZIP_DEFLATED
			entry.external_attr = 0o100644 << 16
			z.writestr(entry, plain(source).read_bytes(), compresslevel=9)
	verify_portable(archive, sources)


def release_names(version):
	if not re.fullmatch(r'\d+\.\d+\.\d+', version): raise ValueError('Invalid release version.')
	return (f'{PREFIX}_v{version}.zip', f'{PREFIX}_v{version}.msi', f'{PREFIX}_Setup_v{version}.exe')


def digest(path):
	sha = hashlib.sha256()
	with plain(path).open('rb') as stream:
		for chunk in iter(lambda: stream.read(1024*1024), b''): sha.update(chunk)
	return sha.hexdigest()


def verify_binary_headers(msi, exe):
	# Basic format sanity only; native MSI validation and Burn build occur before this step.
	with plain(msi).open('rb') as stream:
		if stream.read(8) != bytes.fromhex('D0CF11E0A1B11AE1'): raise ValueError('Invalid MSI compound-file header.')
	with plain(exe).open('rb') as stream:
		header = stream.read(64)
		if len(header) != 64 or header[:2] != b'MZ': raise ValueError('Invalid EXE DOS header.')
		offset = struct.unpack_from('<I', header, 60)[0]
		if offset < 64 or offset > exe.stat().st_size-4: raise ValueError('Invalid EXE PE offset.')
		stream.seek(offset)
		if stream.read(4) != b'PE\0\0': raise ValueError('Invalid EXE PE signature.')


def write_checksums(directory, names):
	(directory/CHECKSUMS).write_text(''.join(f'{digest(directory/name)}  {name}\n' for name in names), encoding='ascii', newline='\n')


def verify_checksums(directory, names):
	actual = plain(directory/CHECKSUMS).read_text(encoding='ascii').splitlines()
	expected = [f'{digest(directory/name)}  {name}' for name in names]
	if actual != expected: raise ValueError('Release SHA-256 manifest mismatch.')


def publish(stage, output, names):
	"""Replace only named outputs, with backups and checksum last; preserve unknown files."""
	plain(output).mkdir(parents=True, exist_ok=True)
	plain(output/'logs').mkdir(exist_ok=True)
	mapping = [(name, name) for name in names] + [(name, f'logs/{name}') for name in LOGS] + [(CHECKSUMS, CHECKSUMS)]
	for source, target in mapping:
		if not plain(stage/source).is_file(): raise FileNotFoundError(source)
		dest = plain(output/target)
		if dest.exists() and not dest.is_file(): raise ValueError(f'Output is not a regular file: {dest}')
	with tempfile.TemporaryDirectory(prefix='.release-publish-', dir=output) as temp:
		work = Path(temp)
		backups = {}
		for i, (source, target) in enumerate(mapping):
			shutil.copyfile(stage/source, work/f'new-{i}')
			if digest(stage/source) != digest(work/f'new-{i}'): raise ValueError(f'Copy verification failed: {source}')
			dest = output/target
			if dest.exists():
				backup = work/f'old-{i}'
				shutil.copyfile(dest, backup)
				backups[target] = backup
		changed = []
		try:
			for i, (_, target) in enumerate(mapping):
				os.replace(work/f'new-{i}', plain(output/target))
				changed.append(target)
			verify_checksums(output, names)
		except BaseException:
			for target in reversed(changed):
				if target in backups: os.replace(backups[target], output/target)
				else: (output/target).unlink(missing_ok=True)
			raise


def build_release(root, stage, output, version):
	names = release_names(version)
	plain(stage).mkdir(parents=True, exist_ok=True)
	if stage == output or stage in output.parents or output in stage.parents: raise ValueError('Release staging and output must be separate directories.')
	verify_binary_headers(stage/names[1], stage/names[2])
	create_portable(root, stage/names[0])
	write_checksums(stage, names)
	verify_checksums(stage, names)
	publish(stage, output, names)
	return names


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	for arg in ('root', 'stage', 'output'): parser.add_argument('--'+arg, required=True, type=Path)
	parser.add_argument('--version', required=True)
	args = parser.parse_args()
	root, stage, output = (plain(p.absolute()).resolve() for p in (args.root, args.stage, args.output))
	for name in build_release(root, stage, output, args.version): print(f'{digest(output/name)}  {name}')


if __name__ == '__main__': main()
