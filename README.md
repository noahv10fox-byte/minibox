# Minibox

A small Linux container runtime. It imports images from directories or tarballs, prepares a root filesystem, applies cgroup limits, and runs commands with namespaces when privileges allow.

## Quick start

```bash
minibox import alpine ./rootfs
minibox images
minibox run alpine -- /bin/echo hello
```

## Limits

- Real namespace isolation requires root and unshare
- Overlay mount requires root; falls back to copy
- No image registry or layered pulls yet