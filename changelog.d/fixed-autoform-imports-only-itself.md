- **autoform no longer imports another copy from the directory it is started
  in.** The work loop's worker processes and its `autoform work list` child
  started `python -m autoform_cli`, which puts the working directory, and any
  `PYTHONPATH`, ahead of the installed package: a directory the loop was
  started from, or a project whose base branch held an `autoform_cli` package,
  ran that code instead of Autoform's. They now start Python in isolated mode
  (`-I`), which still reads the installed package's `.pth` files, editable
  installs included (#896). The Lean runtime daemon already starts from its
  own package's directory.
