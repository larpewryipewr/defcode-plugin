# DefCode GitHub plugin

Read-only GitHub integration for DefCode terminal.

## Install

From a local clone of the DefCode Plugins repository:

~~~bash
defcode plugins install ./examples/github
defcode plugins enable github
~~~

Open DefCode and use:

~~~text
:pluginmenu
:github help
:github repo larpewryipewr/defcode
:github issues larpewryipewr/defcode
:github commits larpewryipewr/defcode 5
:github file larpewryipewr/defcode README.md
:github search python terminal coding assistant
~~~

## Authentication

Public repositories can be inspected without a token, subject to GitHub's unauthenticated API rate limit.

For private repositories or more API quota, set the GITHUB_TOKEN or GH_TOKEN environment variable before launching DefCode. Grant only the read permissions needed for repositories you want to inspect. The plugin does not store or print the token.

## Security and scope

This first plugin release only uses GitHub REST API GET requests. It can show repository metadata, open issues, recent commits, read a repository file and search public repositories. It does not create, update or delete remote data. It is still Python plugin code running with the current user's permissions; review the source before enabling.
