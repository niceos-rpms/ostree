Summary:        Utilities for managing a versioned filesystem repository
Summary(ru):    Утилиты для управления версионным хранилищем файловой системы
Name:           ostree
Version:        2025.7
Release:        1%{?dist}
License:        LGPL-2.1-or-later
URL:            https://ostree.readthedocs.io/en/latest

Source0:        https://github.com/ostreedev/ostree/releases/download/v%{version}/libostree-%{version}.tar.xz
Source1:        91-%{name}.preset

Patch0:         0001-dualboot-support.patch
Patch1:         0002-ostree-Copying-photon-config-to-boot-directory.patch
Patch2:         0003-ostree-Adding-load-env-to-menuentry.patch
Patch3:         0004-Revert-for-commit-https-github.com-ostreedev-ostree-.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  attr-devel
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  bison
BuildRequires:  curl-devel
BuildRequires:  dracut
BuildRequires:  e2fsprogs-devel
BuildRequires:  fuse-devel
BuildRequires:  git
BuildRequires:  glib-devel
BuildRequires:  gobject-introspection-devel
BuildRequires:  gpgme-devel
BuildRequires:  gtk-doc
BuildRequires:  libarchive-devel
BuildRequires:  libcap-devel
BuildRequires:  libselinux-devel
BuildRequires:  libsoup3-devel
BuildRequires:  libtool
BuildRequires:  mkinitcpio
BuildRequires:  openssl-devel
BuildRequires:  sqlite-devel
BuildRequires:  systemd-devel
BuildRequires:  which
BuildRequires:  xz-devel
BuildRequires:  zlib-devel

Requires:       dracut
Requires:       fuse
Requires:       gpgme
Requires:       libassuan
Requires:       libselinux
Requires:       python3-gobject-introspection
Requires:       systemd

%description
OSTree is a versioning system for filesystem trees, designed to manage base operating system images. It supports creating, updating, and rolling back filesystem states, enabling reliable and efficient management of system content.

%description -l ru
OSTree — система управления версиями для директорий (деревьев файлов), предназначенная для управления базовыми системами ОС. Она позволяет создавать, обновлять и откатывать состояния файловой системы, обеспечивая надёжное и эффективное управление системным содержимым.

%package        libs
Summary:        Libraries for working with OSTree
Summary(ru):    Библиотеки для работы с OSTree
Requires:       libsoup3

%description    libs
Libraries for OSTree integration. This subpackage contains the runtime libraries that can be used by other applications to work with OSTree.

%description -l ru libs
Библиотеки для интеграции с OSTree. Подпакет содержит runtime-библиотеки, которые могут использоваться другими приложениями для работы с OSTree.

%package        devel
Summary:        Development files for ostree
Summary(ru):    Файлы разработки для ostree
Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-libs = %{version}-%{release}
Requires:       glib-devel

%description    devel
Headers, symlinks and development files for building applications against ostree.

%description -l ru devel
Файлы разработчика для ostree: заголовки, ссылки на библиотеки и прочие материалы для сборки приложений, использующих ostree.

%package        grub2
Summary:        GRUB2 integration for ostree
Summary(ru):    Интеграция с GRUB2 для ostree
Requires:       grub2
Requires:       grub2-efi
Requires:       %{name} = %{version}-%{release}

%description    grub2
Components for integrating OSTree deployments with the GRUB2 bootloader.

%description -l ru grub2
Компоненты для интеграции развёртываний OSTree с загрузчиком GRUB2.

%prep
%autosetup -p1 -n lib%{name}-%{version}

%build
env NOCONFIGURE=1 ./autogen.sh

%configure \
    --disable-silent-rules \
    --enable-gtk-doc \
    --with-dracut \
    --with-mkinitcpio \
    --with-selinux \
    --enable-libsoup-client-certs \
    --with-soup3

%make_build

%install
%make_install %{?_smp_mflags}
install -D -m 0644 %{SOURCE1} %{buildroot}%{_presetdir}/91-%{name}.preset
install -vdm 0755 %{buildroot}%{_sysconfdir}/%{name}/remotes.d

%post
%systemd_post %{name}-remount.service

%preun
%systemd_preun %{name}-remount.service

%postun
%systemd_postun_with_restart %{name}-remount.service

%clean
rm -rf %{buildroot}/*

%files
%defattr(-,root,root)
%{_bindir}/%{name}
%{_bindir}/rofiles-fuse
%{_datadir}/%{name}
%{_libdir}/initcpio/*
# %dir %{_libdir}/dracut/modules.d/98ostree
# %{_unitdir}/%{name}-finalize-staged.path
# %{_libdir}/dracut/modules.d/98ostree/*
%{_libdir}/dracut/modules.d/50ostree/module-setup.sh
%{_systemdgeneratordir}/%{name}-system-generator
%{_presetdir}/91-%{name}.preset
%{_unitdir}/%{name}*.service
%{_libdir}/%{name}/%{name}-prepare-root
%{_libdir}/%{name}/%{name}-remount
%{_tmpfilesdir}/%{name}-tmpfiles.conf
%config(noreplace) %{_sysconfdir}/dracut.conf.d/%{name}.conf
%config(noreplace) %{_sysconfdir}/%{name}-mkinitcpio.conf
%{_mandir}/man1/%{name}-admin*
%{_libexecdir}/libostree/*
%{_mandir}/man8/ostree-state-overlay@.service.8.gz
%exclude %{_sysconfdir}/grub.d/*%{name}
%exclude %{_libexecdir}/libostree/grub2*

%files libs
%defattr(-,root,root)
%{_sysconfdir}/%{name}
%{_libdir}/*.so.1*
%{_libdir}/girepository-1.0/OSTree-1.0.typelib

%files devel
%defattr(-,root,root)
%{_libdir}/lib*.so
%{_includedir}/*
%{_libdir}/pkgconfig/*
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/gtk-doc/html/%{name}
%{_datadir}/gir-1.0/OSTree-1.0.gir
%exclude %{_mandir}/man1/%{name}-admin*
%{_mandir}/man1/*.gz
%{_mandir}/man5/*.gz

%files grub2
%defattr(-,root,root)
%{_sysconfdir}/grub.d/*%{name}
%{_libexecdir}/libostree/grub2*

%changelog
* Sat Jan 10 2026 NiceOS Team <niceos@ncsgp.ru> - 2025.7-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
