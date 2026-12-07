# Bottles for Fedora COPR

Bottles 67.11 for Fedora 44, 45 and Rawhide. The binary build uses Fedora's
RPM dependencies and `fvs2 >= 0.11.0` from the same COPR project.

| COPR SCM setting | Value |
| --- | --- |
| Clone URL | `https://github.com/fedora-rpms/bottles.git` |
| Committish | `main` |
| Spec file | `bottles.spec` |
| SRPM build method | `make_srpm` |

Publish `fvs2` in each target chroot before building Bottles.
The binary build can run with network access disabled.

Run the SRPM step from the checkout root:

```sh
make -f .copr/Makefile srpm spec=bottles.spec outdir="$PWD/srpm"
```

The Makefile downloads and checks the Bottles release archive. Update
`sources.sha256` when changing the version in the spec.

The vkBasalt configuration dialog uses the optional `python3-vkbasalt-cli`
RPM. The vkBasalt runtime toggle can use the separate `vkBasalt` layer.
