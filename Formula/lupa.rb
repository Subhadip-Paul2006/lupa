class Lupa < Formula
  desc "Watch running Java and Python programs without restarting them"
  homepage "https://github.com/uselupa/lupa"
  url "https://github.com/uselupa/lupa/releases/download/v0.41.0/lupa-agent.zip"
  version "0.41.0"
  sha256 "67ec07f091ad4edc9bb81009ba4c873096d7df306a795bb1aff60fbdb92b7e77"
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
