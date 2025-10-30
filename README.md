<!--suppress HtmlDeprecatedAttribute-->
<div align="center">
   <h1>📂 showmount</h1>

</div>

<hr />

<div align="center">

[💼 Purpose](#purpose)

</div>

<hr />

# Purpose

This package implements the `showmount` command in a cross-platform manner. 
It is meant to enable the automated analysis of NFS servers and assist
with digital forensics efforts.

This package is still under development.

# Usage

When installed, a `showmountpy` command is available. For example, to list
exported mount points on the local host:

```shell
showmountpy -e 0.0.0.0
```