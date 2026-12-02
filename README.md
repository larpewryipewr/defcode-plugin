# DefCode Plugins

Репозиторий официальной спецификации и стартовых примеров для системы расширений DefCode.

- Главная программа: https://github.com/larpewryipewr/defcode
- Версия API плагинов: 1
- Формат модуля: локальная папка с plugin.json и Python entrypoint

## Быстрый старт

Скопируй или клонируй папку нужного примера на свой компьютер, затем укажи её путь:

~~~bash
defcode plugins install ./examples/hello
defcode plugins list
defcode plugins enable hello
~~~

DefCode попросит явно подтвердить включение. Отключение:

~~~bash
defcode plugins disable hello
~~~

## Важно о безопасности

Плагины — это произвольный Python-код. Они исполняются с правами текущего пользователя, не изолированы в песочнице и могут читать файлы или обращаться к сети. Проверяй весь код и зависимости до установки и включения. Поле API version обеспечивает совместимость интерфейса, а не безопасность.


## First official integration: GitHub

This repository includes a read-only GitHub plugin for DefCode in examples/github.

Clone this repository and install the plugin into DefCode:

~~~bash
git clone https://github.com/larpewryipewr/defcode-plugin.git
defcode plugins install ./defcode-plugin/examples/github
defcode plugins enable github
~~~

Open the plugin manager with :pluginmenu, or use these commands:

~~~text
:github help
:github repo OWNER/REPO
:github issues OWNER/REPO
:github commits OWNER/REPO 5
:github file OWNER/REPO README.md
:github search python terminal coding assistant
~~~

Public repository information works without a token within GitHub's unauthenticated API limit. For private repositories, set GITHUB_TOKEN or GH_TOKEN in your operating system environment. The plugin uses read-only GET requests and does not create, edit or delete remote data.

Review plugin source before enabling it. Plugins run with the current user's permissions and are not sandboxed.
