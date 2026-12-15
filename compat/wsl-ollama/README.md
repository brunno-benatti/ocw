# Ponte opcional WSL NAT

Ponte original sem alterações: Windows 127.0.0.1:18080, Ubuntu
127.0.0.1:18081. Requer Python 3 e curl.exe acessível por interop.
Não altera NAT, firewall ou Ollama; não é um sandbox ou serviço autenticado.
O endpoint de catálogo pode listar todos os modelos do Ollama.

## Instalação nova

No diretório raiz do pacote, com a porta 18081 livre e sem outra ponte:

```bash
(
set -eu
umask 077
app="$HOME/.local/share/ocw"
unit="$HOME/.config/systemd/user/ocw-ollama-bridge.service"
curl_bin="$(command -v curl.exe)"
curl_dir="$(dirname "$curl_bin")"
[ -z "$(ss -Hltn 'sport = :18081')" ]
[ ! -e "$unit" ] && [ ! -L "$unit" ]
[ ! -e "$app/compat/wsl-ollama/bridge.py" ] && [ ! -L "$app/compat/wsl-ollama/bridge.py" ]
install -D -m 600 compat/wsl-ollama/bridge.py "$app/compat/wsl-ollama/bridge.py"
mkdir -p "$(dirname "$unit")"
sed -e "s|@HOME@|$HOME|g" -e "s|@CURL_DIR@|$curl_dir|g" compat/wsl-ollama/ocw-ollama-bridge.service.in > "$unit"
systemctl --user daemon-reload
systemctl --user enable --now ocw-ollama-bridge.service
curl --noproxy '*' -fsS http://127.0.0.1:18081/v1/models
)
```

Não sobrescreva uma unit preexistente. Confirme `systemctl --user status`
e a presença do modelo esperado. Em caso de falha consulte
`journalctl --user -u ocw-ollama-bridge.service`; não exponha outra interface.
O serviço foi exercitado com o WSL já ativo. O boot frio depende do
systemd de usuário e da interop Windows; não foi homologado.
Após iniciar o WSL, se necessário use `systemctl --user start ocw-ollama-bridge.service`.
Para parar: `systemctl --user stop ocw-ollama-bridge.service`.
Para rollback: restaurar unit arquivada ou desabilitar a nova e voltar
à ponte anterior, apenas se a porta estiver livre.
