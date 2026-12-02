# Hello plugin

Minimal example for DefCode Plugin API v1.

Install the folder from your local clone:

~~~bash
defcode plugins install ./examples/hello
defcode plugins enable hello
~~~

Then use the command in DefCode:

~~~text
:hello
:hello developer
~~~

This plugin only prints a greeting and does not make network requests or read local files.
