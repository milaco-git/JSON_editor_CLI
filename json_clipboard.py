"""Clipboard adapters. No GUI initialization in CLI mode."""
import os
import shutil
import subprocess
import sys


def copy_text(text):
	if os.name=='nt':
		import ctypes
		from ctypes import wintypes
		u=ctypes.WinDLL('user32',use_last_error=True);k=ctypes.WinDLL('kernel32',use_last_error=True)
		k.GlobalAlloc.argtypes=[wintypes.UINT,ctypes.c_size_t];k.GlobalAlloc.restype=wintypes.HGLOBAL
		k.GlobalLock.argtypes=[wintypes.HGLOBAL];k.GlobalLock.restype=ctypes.c_void_p
		k.GlobalUnlock.argtypes=[wintypes.HGLOBAL];k.GlobalFree.argtypes=[wintypes.HGLOBAL];k.GlobalFree.restype=wintypes.HGLOBAL
		u.OpenClipboard.argtypes=[wintypes.HWND];u.SetClipboardData.argtypes=[wintypes.UINT,wintypes.HANDLE];u.SetClipboardData.restype=wintypes.HANDLE
		# An owner window is needed for EmptyClipboard/SetClipboardData on Windows.
		u.CreateWindowExW.argtypes=[wintypes.DWORD,wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wintypes.HWND,wintypes.HMENU,wintypes.HINSTANCE,ctypes.c_void_p];u.CreateWindowExW.restype=wintypes.HWND
		u.DestroyWindow.argtypes=[wintypes.HWND]
		hwnd=u.CreateWindowExW(0,'STATIC','JSON_editor_CLI',0,0,0,0,0,None,None,None,None)
		if not hwnd:raise RuntimeError('Cannot create clipboard owner.')
		try:
			if not u.OpenClipboard(hwnd):raise RuntimeError('Clipboard is busy.')
			try:
				raw=(text+'\0').encode('utf-16-le');h=k.GlobalAlloc(2,len(raw))
				if not h:raise MemoryError('Clipboard allocation failed.')
				try:
					p=k.GlobalLock(h)
					if not p:raise RuntimeError('Clipboard lock failed.')
					ctypes.memmove(p,raw,len(raw));k.GlobalUnlock(h)
					if not u.EmptyClipboard() or not u.SetClipboardData(13,h):raise RuntimeError('Clipboard write failed.')
					h=None
				finally:
					if h:k.GlobalFree(h)
			finally:u.CloseClipboard()
		finally:u.DestroyWindow(hwnd)
		return
	cmd=next((c for c in ([['pbcopy']] if sys.platform=='darwin' else [['wl-copy'],['xclip','-selection','clipboard'],['xsel','--clipboard','--input']]) if shutil.which(c[0])),None)
	if not cmd:raise RuntimeError('Clipboard service unavailable; use --print or --print-node.')
	subprocess.run(cmd,input=text.encode('utf-8'),check=True,timeout=10)
