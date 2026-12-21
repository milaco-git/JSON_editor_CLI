# V1.2.0 Phase 3 validation

Baseline: Phase 2 source archive, preserved. Previous report and log retained in docs/history. The user supplied a screenshot confirming successful native MSI compilation; no independent MSI runtime or Burn logs were supplied. No native Windows build was performed in this environment.

The Linux full suite was interrupted by the execution time limit after the GUI group and part of the installed runtime group. Remaining groups were rerun separately. See docs/TEST_RESULTS_V1.2.txt for actual output; no claim of a single uninterrupted successful suite is made. Three new static Burn tests check chain, version, registry discovery, permanent prerequisite, pinned payload and consent. Static checks do not prove WiX schema compilation or native behavior.

Application modules, launchers and Product.wxs/UI.wxs remain byte-identical to Phase 2. New bundle source and scripts are delivered without binaries. Python download/signature verification and Burn compilation must be exercised on Windows. The embedded Python installer is pinned to 3.14.11, with the published SHA-256; no claim of independent binary verification is made in this environment. Standard registry discovery may miss unregistered interpreters or detect stale installs; MSI verifies selected runtime. Python remains installed on cancellation/rollback. Optional user-data removal, signing and complete portable release packaging are pending. No commit/push performed.

## Phase 3 revision 2 — build log correction

Requirement JSON-CLI-V1.2-013: pre-create bundle-build.log so that a quiet WiX build can still publish its log. The user confirmed the Windows build worked after applying this correction manually. No native Windows execution was performed by the authoring environment. No claim is made about installation, offline operation, repair, upgrade or uninstall. The Phase 3 application and WiX XML sources are unchanged. Only the static installer and bundle regression groups were rerun for this revision; the previous application results are inherited, not newly executed. See the appended test output in docs/TEST_RESULTS_V1.2.txt.
