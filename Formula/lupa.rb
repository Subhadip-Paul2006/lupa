class Lupa < Formula
  desc "Watch running Java and Python programs without restarting them"
  homepage "https://github.com/uselupa/lupa"
  url "https://github.com/uselupa/lupa/releases/download/v0.39.2/lupa-agent.zip"
  version "0.39.2"
  sha256 "0c2fbaabe539f4b872e1fac89a264eb6eef5d50244c2b24b1574c8b1133abeb2"
  license "Apache-2.0"

  depends_on "openjdk@21"
  depends_on "python@3.12"

  def install
    libexec.install "lupa", "lupa-agent.jar", "python"
    chmod 0755, libexec/"lupa"
    # The launcher locates its runtime files relative to $0, so do not symlink it.
    (bin/"lupa").write_env_script libexec/"lupa",
                                 PATH: "#{formula_opt_bin("openjdk@21")}:#{formula_opt_bin("python@3.12")}:$PATH"
  end

  test do
    assert_equal "lupa agent #{version}", shell_output("#{bin}/lupa --version").strip
    assert_match "Options for run", shell_output("#{bin}/lupa --help")
    output = shell_output("#{bin}/lupa run --server http://127.0.0.1:7400 --app brew-test /usr/bin/env")
    assert_includes output, "-javaagent:#{libexec}/lupa-agent.jar="
    assert_includes output, "#{libexec}/python/lupa_agent/boot:#{libexec}/python"
    assert_includes output, "LUPA_AUTOSTART=1"
    assert_path_exists libexec/"python/lupa_agent/__init__.py"
  end
end
