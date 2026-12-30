# Site do Baulo

Site público do app **Baulo** ("Baulo bloqueia apps"), publicado pelo GitHub Pages.
Aqui ficam só a página de apresentação e os **Termos de Uso** e a **Política de Privacidade**,
em português, espanhol, italiano e inglês. **O código do app não fica aqui** (ele está num
repositório privado).

Responsável: TEPUIS SAUDE DIGITAL LTDA · CNPJ 70.792.888/0001-28 · Contato: appbaulo@gmail.com

## Endereços (para a Google Play)

- Política de Privacidade: https://macielinfec.github.io/baulo-site/politica-de-privacidade.html
- Termos de Uso: https://macielinfec.github.io/baulo-site/termos-de-uso.html

Esses endereços não devem mudar depois que o app for publicado.

## Como atualizar

Os textos vêm dos arquivos `docs/legal/*.md` do app (os mesmos que o app mostra).
Mudou um texto lá? Com os dois repositórios lado a lado, rode:

    python3 ferramentas/gerar.py ../basta-flutter

e envie as páginas geradas. O logo e a fonte Silkscreen (licença OFL em `fontes/`) também
são copiados do app.
