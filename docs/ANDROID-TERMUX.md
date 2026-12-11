# Android / Termux

Target: Android ARM64 with Termux. No root, proot, or Android Studio is required for the CLI.

```bash
pkg update -y
pkg install -y python git
```

Optional tools such as Node.js or Go can be installed separately. Run `agx doctor` to inspect the environment.

Android shared-storage permission is not requested automatically. Only run `termux-setup-storage` if you understand and need that access. Prefer a private workspace under `~/projects`, and avoid running autonomous agents from `/`, the whole home directory, or shared storage.

Agent CLIs have independent installation requirements. Verify their official documentation and Android/ARM64 compatibility before installing.
