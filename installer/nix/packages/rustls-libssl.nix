# nixpkgs 26.05 ships 0.2.1, which lacks SSL_CTX_set_client_hello_cb and SSL_group_to_name.
# Taken from https://github.com/NixOS/nixpkgs/pull/598744 minus its aws-lc input;
# drop once a nixpkgs release carries 0.2.2.

{
  lib,
  stdenv,
  llvmPackages,
  rustPlatform,
  fetchFromGitHub,
  pkg-config,
  openssl,
}:

let
  target = stdenv.hostPlatform.rust.rustcTargetSpec;
  libExt = stdenv.hostPlatform.extensions.sharedLibrary;
in
rustPlatform.buildRustPackage (finalAttrs: {
  pname = "rustls-libssl";
  version = "0.2.2";

  src = fetchFromGitHub {
    owner = "rustls";
    repo = "rustls-openssl-compat";
    tag = "v/${finalAttrs.version}";
    hash = "sha256-P9N5+eurRrqkXRmRT66KA4rJFJhvv8rM5C+Q6EiB1mw=";
  };

  cargoHash = "sha256-dtk1Xuzwj8cQ2CuOMbW6aan3jEogHqt/21osBprA5uc=";

  nativeBuildInputs = [
    pkg-config # for openssl-sys
    llvmPackages.bintools # build.rs specifies LLD as linker
  ];

  # aws-lc-sys builds its own aws-lc with prefixed symbols; a system aws-lc
  # would hand its headers to openssl-sys in place of OpenSSL's.
  buildInputs = [ openssl ];

  preCheck = ''
    # tests dlopen libcrypto.so.3
    export LD_LIBRARY_PATH=${lib.makeLibraryPath [ openssl ]}
  '';

  # rustls-libssl normally wants to be swapped in for libssl, and reuses
  # libcrypto. Here, we accomplish something similar by symlinking most of
  # OpenSSL, replacing only libssl.
  outputs = [
    "out"
    "dev"
  ];
  installPhase = ''
    runHook preInstall

    mkdir -p $out/lib $dev/lib/pkgconfig

    mv target/${target}/release/libssl${libExt} $out/lib/libssl${libExt}.3
    ln -s libssl${libExt}.3 $out/lib/libssl${libExt}

    ln -s ${openssl.out}/lib/libcrypto${libExt}.3 $out/lib/
    ln -s libcrypto${libExt}.3 $out/lib/libcrypto${libExt}

    if [[ -e ${openssl.out}/lib/engines-3 ]]; then
      ln -s ${openssl.out}/lib/engines-3 $out/lib/
    fi
    if [[ -e ${openssl.out}/lib/ossl-modules ]]; then
      ln -s ${openssl.out}/lib/ossl-modules $out/lib/
    fi

    ln -s ${openssl.dev}/include $dev/

    cp ${openssl.dev}/lib/pkgconfig/*.pc $dev/lib/pkgconfig/
    sed -i \
      -e "s|${openssl.out}|$out|g" \
      -e "s|${openssl.dev}|$dev|g" \
      $dev/lib/pkgconfig/*.pc

    runHook postInstall
  '';
})
