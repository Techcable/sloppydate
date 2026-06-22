# sloppydate
Date-time parsing that works for my use cases.

Right now, this is just a thin wrapper around the parser in the python [dateutil library](https://github.com/dateutil/dateutil).

We cannot use [jiff](https://github.com/BurntSushi/jiff/) for parsing as it doesn't support "locale output."
See [BurntSushi/bttf#20](https://github.com/BurntSushi/bttf/issues/20) for details.

## License
This template repository, including all the scripts in it are licensed under either the [Apache 2.0 License](./LICENSE-APACHE.txt) or [MIT License](./LICENSE-MIT.txt) at your option.

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in this project by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
