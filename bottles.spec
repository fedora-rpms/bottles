%global appid com.usebottles.bottles

Name:           bottles
Epoch:          2
Version:        67.13
Release:        1%{?dist}
Summary:        Easily manage Wine prefixes using environments

License:        GPL-3.0-only AND ODbL-1.0 AND DbCL-1.0 AND LGPL-2.1-or-later
URL:            https://usebottles.com/
Source0:        https://github.com/bottlesdevs/Bottles/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz
# Upstream intentionally supports only sandboxed Flatpak/Cpak builds. Keep the
# native Fedora package usable without pretending to be Cpak (which would make
# the application non-unique and change other runtime behaviour).
Patch0:         support-native-packages.patch
# Keep the Bottles adapter compatible with the fixed standalone FVS2 CLI.
Patch1:         fix-fvs2-adapter.patch
Source1:        test-bottles-fvs2.py
Patch2:         use-system-vdf.patch
# The editor can use vkbasalt-cli when a Fedora RPM is available.
Patch3:         optional-vkbasalt-cli.patch

BuildArch:      noarch

# Build toolchain
BuildRequires:  meson >= 1.5.0
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  python3-pyyaml
BuildRequires:  python3-vdf >= 3.4
BuildRequires:  python3-gobject
BuildRequires:  libsecret
BuildRequires:  fvs2 >= 0.11.0
BuildRequires:  blueprint-compiler >= 0.16.0
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.7
# Typelibs needed by blueprint-compiler to resolve .blp files at build time
BuildRequires:  gtk4
BuildRequires:  libadwaita
BuildRequires:  gtksourceview5

# Runtime GI stack imported by Bottles (Gtk4/Adw1/GtkSource5/Xdp/XdpGtk4)
Requires:       gtk4
Requires:       libadwaita >= 1.7
Requires:       gtksourceview5
Requires:       libportal
Requires:       libportal-gtk4
Requires:       libsecret
Requires:       python3-gobject
# Runtime Python dependencies available in Fedora
Requires:       python3-chardet
Requires:       python3-icoextract
Requires:       python3-markdown
Requires:       python3-pathvalidate
Requires:       python3-pefile
Requires:       python3-pycurl
Requires:       python3-pyyaml
Requires:       python3-requests
Requires:       python3-vdf >= 3.4
Requires:       python3-yara
Requires:       python3-patool
# External tools used by the backend
Requires:       7zip
Requires:       cabextract
Requires:       dconf
Requires:       ImageMagick
Requires:       xdpyinfo
# Bottles ships the Python adapter but executes this external CLI for every
# versioning operation. The package is maintained separately in this COPR.
Requires:       fvs2 >= 0.11.0

# Wine and gaming helpers are optional at install time
Suggests:       wine
Suggests:       dxvk
Suggests:       gamemode
Suggests:       mangohud
Suggests:       vkBasalt
Suggests:       gamescope
Suggests:       python3-pysocks
Suggests:       xterm
# Optional runtime helpers used by feature-specific code paths
Recommends:     python3-vkbasalt-cli
Recommends:     umu-launcher >= 1.4.4
Recommends:     vulkan-tools
Recommends:     vmtouch
Recommends:     desktop-file-utils
Recommends:     bubblewrap

%description
Bottles lets you easily manage Windows prefixes on your favorite Linux
distribution. Prefixes are environments in which Windows software runs through
runners — compatibility layers capable of running Windows applications on Linux.

%prep
%autosetup -n Bottles-%{version} -p1
# Remove the ValvePython copies now that all callers use Fedora's module.
rm bottles/backend/utils/vdf.py bottles/backend/models/vdict.py

%build
%meson
%meson_build

%install
%meson_install
desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    --remove-category=Game --remove-category=Graphics \
    --remove-category=3DGraphics --remove-category=Emulator \
    %{buildroot}%{_datadir}/applications/%{appid}.desktop
%find_lang %{appid}

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{appid}.desktop
%{__python3} -m compileall -q bottles
%{__python3} -c 'from vdf import VDFDict, binary_load, binary_dumps'
glib-compile-schemas --strict --dry-run %{buildroot}%{_datadir}/glib-2.0/schemas
# The frontend imports the identity bridge and its Secret typelib at startup.
%{__python3} -c 'import gi; gi.require_version("Secret", "1"); from gi.repository import Secret'
# Exercise the installed Python modules and the real external FVS2 CLI.
PYTHONPATH=%{buildroot}%{_datadir}/bottles %{__python3} %{SOURCE1}
PYTHONPATH=%{buildroot}%{_datadir}/bottles %{__python3} -m pytest -q bottles/tests/fvs/test_repo.py

%files -f %{appid}.lang
%license COPYING.md
%license %{_licensedir}/%{appid}/eagle-intel-data-license.txt
%doc README.md
%{_bindir}/bottles
%{_bindir}/bottles-cli
%{_datadir}/bottles
%{_datadir}/applications/%{appid}.desktop
%{_datadir}/metainfo/%{appid}.metainfo.xml
%{_datadir}/glib-2.0/schemas/%{appid}.gschema.xml
%{_datadir}/icons/hicolor/scalable/apps/%{appid}.svg
%{_datadir}/icons/hicolor/scalable/apps/*-runner.svg
%{_datadir}/icons/hicolor/symbolic/apps/%{appid}-symbolic.svg

%changelog
* Sat Dec 26 2026 Bottles COPR maintainers - 2:67.13-1
- Update to Bottles 67.13
- Refresh the system VDF patch for the updated Steam tests

* Sun Dec 20 2026 Bottles COPR maintainers - 2:67.12-1
- Update to Bottles 67.12
- Drop the upstreamed logging fix and keep FVS2 no-op commit handling

* Tue Dec 08 2026 Bottles COPR maintainers - 2:67.11-2
- Keep a single main category in the Bottles desktop entry

* Mon Dec 07 2026 Bottles COPR maintainers - 2:67.11-1
- Update to Bottles 67.11
- Refresh the native-package patch for the updated gaming settings view

* Thu Dec 03 2026 Bottles COPR maintainers - 2:67.7-1
- Update to Bottles 67.7 and refresh the native build patch
- Fetch and verify the release archive during make_srpm
- Use Fedora's VDF library and make the vkBasalt editor dependency optional
- Keep the external FVS2 CLI dependency and integration checks

* Thu Nov 05 2026 Dmitry <vertigo-red@copr> - 2:67.6-1
- Update to Bottles 67.6
- Refresh the native-package patch for the new upstream sources
- Retain FVS2 0.11.0 compatibility fixes and adapter checks

* Fri Oct 30 2026 Dmitry <vertigo-red@copr> - 2:67.5-1
- Update to Bottles 67.5
- Rebase native-package support and retain the FVS2 adapter fixes
- Require libsecret for the identity bridge imported by the frontend
- Verify that the Secret typelib is available during package checks

* Thu Oct 22 2026 Dmitry <vertigo-red@copr> - 2:67.4-1
- Update to Bottles 67.4 and rebase native-package support
- Require libadwaita 1.7 for the Adw.WrapBox UI component
- Require FVS2 0.11.0 with working empty-file and symlink snapshots
- Fix legacy versioning logging and recognize successful FVS2 no-op commits
- Exercise the installed adapter and cancellation/locking tests during builds
- Recommend bubblewrap for the optional per-bottle sandbox

* Sun Aug 23 2026 Dmitry <vertigo-red@copr> - 2:66.8-2
- Update to Bottles 66.8
- Track the upstream com.usebottles.bottles translation domain
- Rebase the native-package patch without emulating Cpak at runtime
- Require the separately packaged fvs2 0.1.5 used by versioning
- Replace removed Fedora p7zip dependency with 7zip
- Add libportal-gtk4 for the newly imported XdpGtk4 typelib
- Package Eagle intelligence data, its licenses, and the new runner icons
- Add weak dependencies for the new UMU integration and SOCKS proxy support

* Fri Jun 19 2026 Dmitry <vertigo-red@copr> - 2:64.1-1
- Initial Fedora packaging of Bottles 64.1 for COPR
- Ported from the openSUSE spec; switched to Fedora naming conventions
- Trimmed unused GI deps (WebKit/Handy/GtkSource-4); kept Gtk4/Adw1/GtkSource5/Xdp
- Folded translations into the main package via %%find_lang
- Dropped external python3-fvs: 64.1 vendors its own bottles.fvs wrapper
- Versioning (FVS2) shells out to the external "fvs2" Go binary; added as a
  weak dep since it was not yet built in the COPR
