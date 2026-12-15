# OCW 0.1.0-alpha.1

Distribuição declarativa: OpenCode Desktop oficial 2.5.1, Build,
Ollama local, Qwen3.5 4B, contexto declarado de 16000 e skill
Verification Before Completion v7.1.0. Sem runtime próprio.
A prova anterior validou 4 testes; a instalação consolidada abriu e
realizou inferência local. Aceite de workspace/skill conforme recibo.

## Instalação nova (Ubuntu 24.04 / WSLg)

Pré-requisitos: Ollama existente, AppImage e CLI Linux x64 oficiais
2.5.1, Python 3, gio, systemd de usuário para a ponte opcional.
Bibliotecas observadas: libnspr4, libnss3, libasound2t64,
libgtk-3-0t64 e libgbm1. Não baixar novamente se já disponíveis.
Release: https://github.com/anomalyco/opencode/releases/tag/v2.5.1

Execute a partir da raiz do pacote. Informe os caminhos dos binários
oficiais em APPIMAGE e CLI_SOURCE. Verifique o manifesto e as portas
49375 e 18081; não sobrescreva instalações ou listeners existentes.
Os comandos abaixo destinam-se a um perfil novo e HOME simples.

```bash
(
set -eu
umask 077
sha256sum -c SHA256SUMS
printf '%s  %s\n' d194cd6b36cc45fd8167e000af8e4462a3a7ce3793e3b33fd80f1549dc302fc4 "$APPIMAGE" | sha256sum -c -
"$CLI_SOURCE" --version
app="$HOME/.local/share/ocw"
cfg="$HOME/.config/ocw"
entry="$HOME/.local/share/applications/ocw.desktop"
for p in "$app" "$cfg" "$entry"; do
    if [ -e "$p" ] || [ -L "$p" ]; then echo "Destino existente: $p" >&2; exit 1; fi
done
[ -z "$(ss -Hltn 'sport = :49375')" ]
install -D -m 700 "$APPIMAGE" "$app/OpenCode.AppImage"
install -D -m 600 config/opencode.jsonc.example "$cfg/opencode/opencode.jsonc"
for f in SKILL.md LICENSE; do
    install -D -m 600 "skills/verification-before-completion/$f" "$cfg/opencode/skills/verification-before-completion/$f"
done
mkdir -p "$(dirname "$entry")"
sed "s|@HOME@|$HOME|g" desktop/ocw.desktop.in > "$entry"
env -u OPENCODE_CONFIG -u OPENCODE_CONFIG_CONTENT -u OPENCODE_CONFIG_DIR XDG_CONFIG_HOME="$cfg" XDG_DATA_HOME="$HOME/.local/share/ocw-data" XDG_CACHE_HOME="$HOME/.cache/ocw" XDG_STATE_HOME="$HOME/.local/state/ocw/app" "$CLI_SOURCE" service set port 49375
)
```

O perfil instalado é a fonte operacional única de modelo, endpoint,
contexto, compactação e políticas compartilhadas. Permissões específicas
pertencem ao projeto. O perfil não é um sandbox. Não copiar credenciais,
sessões ou cache. O modelo deve ter contexto correspondente no Ollama.
Para WSL NAT com Ollama Windows, siga compat/wsl-ollama/README.md.
Se houver acesso direto, dispense a ponte e ajuste o endpoint instalado.

## Uso

Ollama disponível, ponte ativa quando necessária; abra OCW pelo menu
ou `gio launch "$HOME/.local/share/applications/ocw.desktop"`.
Selecione o projeto pela interface e confirme Build e Qwen local.
Para abrir um caminho explícito com deep link, utilize o AppImage com
as mesmas variáveis XDG do atalho e argumento
`opencode://new-session?directory=CAMINHO_ABSOLUTO_CODIFICADO`.
O diretório atual do shell não seleciona o projeto.
A porta do backend é 49375 neste perfil; em caso de conflito, escolha
outra porta livre com `opencode service set port` no perfil OCW.
Nunca encerre um backend de outro perfil para liberar a porta.

## Atualização / rollback / remoção

Feche o Desktop e, para mudanças no backend, use `service stop` pelo
CLI oficial com as variáveis XDG do OCW. Não pare outros perfis.
Antes de atualizar, arquive o pacote, binário, perfil, atalho e unit
se existentes; compare o novo exemplo, preserve as escolhas locais.
Atualize somente os componentes aprovados; mantenha a licença da skill.
Rollback: restaure os arquivos arquivados, recarregue systemd de usuário
se a unit mudou e inicie novamente. Não restaure sessões por padrão.
Remoção: pare apenas o backend e a ponte OCW, desabilite a unit opcional,
arquive app, cfg, entry e unit; execute `systemctl --user daemon-reload`
quando remover a unit. Preserve dados/cache/estado até decisão explícita.
Nunca remova ~/.local/state/ocw inteiro: contém checkpoints.
