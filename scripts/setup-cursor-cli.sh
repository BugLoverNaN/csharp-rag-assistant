#!/usr/bin/env bash
# Install and configure Cursor CLI on a remote Linux/macOS machine (SSH).
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/BugLoverNaN/csharp-rag-assistant/cursor/setup-cursor-cli-ssh-17ae/scripts/setup-cursor-cli.sh | bash
# Or after cloning the repo:
#   CURSOR_API_KEY=your_key bash scripts/setup-cursor-cli.sh
set -euo pipefail

CURSOR_API_KEY="${CURSOR_API_KEY:-}"
INSTALL_DIR="${HOME}/.local/bin"
ENV_FILE="${HOME}/.config/cursor/cli.env"
SHELL_RC=""

detect_shell_rc() {
  local shell_name
  shell_name="$(basename "${SHELL:-bash}")"
  case "${shell_name}" in
    zsh)  SHELL_RC="${HOME}/.zshrc" ;;
    bash) SHELL_RC="${HOME}/.bashrc" ;;
    *)    SHELL_RC="${HOME}/.profile" ;;
  esac
}

ensure_path() {
  if ! echo ":${PATH}:" | grep -q ":${INSTALL_DIR}:"; then
    echo "export PATH=\"${INSTALL_DIR}:\$PATH\"" >> "${SHELL_RC}"
    export PATH="${INSTALL_DIR}:${PATH}"
    echo "Added ${INSTALL_DIR} to PATH in ${SHELL_RC}"
  fi
}

install_cli() {
  if command -v agent >/dev/null 2>&1; then
    echo "Cursor CLI already installed: $(agent --version)"
    return
  fi

  echo "Installing Cursor CLI..."
  curl https://cursor.com/install -fsS | bash
  export PATH="${INSTALL_DIR}:${PATH}"
}

configure_api_key() {
  mkdir -p "$(dirname "${ENV_FILE}")"
  chmod 700 "$(dirname "${ENV_FILE}")"

  if [[ -z "${CURSOR_API_KEY}" ]]; then
    echo ""
    echo "Paste your Cursor API key from https://cursor.com/dashboard/api"
    echo "(input hidden; press Enter when done)"
    read -rs CURSOR_API_KEY
    echo ""
  fi

  if [[ -z "${CURSOR_API_KEY}" ]]; then
    echo "No API key provided. You can log in later with:"
    echo "  NO_OPEN_BROWSER=1 agent login"
    return
  fi

  cat > "${ENV_FILE}" <<EOF
# Cursor CLI credentials — keep this file private
export CURSOR_API_KEY="${CURSOR_API_KEY}"
EOF
  chmod 600 "${ENV_FILE}"

  local source_line="source \"${ENV_FILE}\""
  if ! grep -Fq "${ENV_FILE}" "${SHELL_RC}" 2>/dev/null; then
    echo "" >> "${SHELL_RC}"
    echo "# Cursor CLI" >> "${SHELL_RC}"
    echo "${source_line}" >> "${SHELL_RC}"
  fi

  # shellcheck disable=SC1090
  source "${ENV_FILE}"
  echo "Saved API key to ${ENV_FILE}"
}

add_aliases() {
  local alias_block="
# Cursor CLI shortcuts
alias cask='agent --mode=ask'
alias cplan='agent --mode=plan'
alias cagent='agent'
"
  if ! grep -Fq "alias cask=" "${SHELL_RC}" 2>/dev/null; then
    echo "${alias_block}" >> "${SHELL_RC}"
    echo "Added aliases: cask, cplan, cagent"
  fi
}

verify_install() {
  export PATH="${INSTALL_DIR}:${PATH}"

  if ! command -v agent >/dev/null 2>&1; then
    echo "ERROR: agent command not found. Check PATH: ${PATH}"
    exit 1
  fi

  echo ""
  echo "=== Cursor CLI installed ==="
  agent --version
  echo ""

  if [[ -n "${CURSOR_API_KEY:-}" ]]; then
    echo "Checking authentication..."
    agent status || true
    echo ""
    echo "Quick test (Ask mode):"
    echo "  agent --mode=ask -p \"hi\""
    echo ""
    echo "Or use alias after: source ${SHELL_RC}"
    echo "  cask -p \"读一下当前目录，给我规划\""
  else
    echo "Authenticate with one of:"
    echo "  export CURSOR_API_KEY=your_key"
    echo "  NO_OPEN_BROWSER=1 agent login"
  fi
}

main() {
  detect_shell_rc
  echo "Using shell config: ${SHELL_RC}"
  install_cli
  ensure_path
  configure_api_key
  add_aliases
  verify_install
}

main "$@"
