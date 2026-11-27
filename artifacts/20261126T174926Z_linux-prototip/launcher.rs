use std::env;
use std::io;
use std::os::unix::process::CommandExt;
use std::process::{self, Command};

fn run() -> io::Result<()> {
    let executable = env::current_exe()?;
    let root = executable.parent().ok_or_else(|| {
        io::Error::new(io::ErrorKind::NotFound, "KITE2 program folder could not be found")
    })?;
    let runtime = root.join("runtime");
    let work = root.join("work");
    let python = runtime.join("python/bin/python3.11");
    let worker = runtime.join("worker/portable_cli.py");

    let mut command = Command::new(python);
    command
        .env_clear()
        .env("PATH", "/usr/bin:/bin:/usr/sbin:/sbin:/usr/lib/wsl/lib")
        .env("LANG", "C.UTF-8")
        .env("LC_ALL", "C.UTF-8")
        .env("HOME", work.join("home"))
        .env("TMPDIR", work.join("tmp"))
        .env("XDG_CACHE_HOME", work.join("cache/xdg"))
        .env("TORCH_HOME", work.join("cache/torch"))
        .env("TRITON_CACHE_DIR", work.join("cache/triton"))
        .env("BOLTZ_CACHE", work.join("home/kite2_wsl/cache/boltz"))
        .env("ZIG_GLOBAL_CACHE_DIR", work.join("cache/zig"))
        .env("ZIG_LOCAL_CACHE_DIR", work.join("cache/zig"))
        .env("CC", runtime.join("zigcc"))
        .arg("-I")
        .arg("-B")
        .arg(worker)
        .args(env::args_os().skip(1));
    if let Some(device) = env::var_os("CUDA_VISIBLE_DEVICES") {
        command.env("CUDA_VISIBLE_DEVICES", device);
    }
    Err(command.exec())
}

fn main() {
    if let Err(error) = run() {
        eprintln!("KITE2: could not start the bundled runtime: {error}");
        process::exit(5);
    }
}
