# Use from Python

<!-- agent-hint
covers: the class, the entry point, the arguments of search(), the result fields, errors
source: ovos_media_provider_somafm/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/search.md
-->

This page is for a developer who calls the plugin from Python code.
The [README](../README.md) has a short example.

## Class and entry point

The class is `ovos_media_provider_somafm.SomaFMMediaProvider`.
It is a `MediaProvider` of `ovos-plugin-manager`.
Its name is `somafm`.
The package registers it as `somafm` in the entry point group `opm.media.provider`.

The constructor takes one optional `config` dictionary.
The class reads the key `max_results` from it.

## Arguments of `search()`

| Argument | Default | Use in this plugin |
|---|---|---|
| `signals` | required | The plugin reads `medium`, `title` and `content_genres`. |
| `lang` | `"en-us"` | Selects the word lists for a title that names SomaFM. |
| `supported_playback_types` | `None` | Not used. |
| `blocked_genres` | `None` | Not used. |
| `region` | `None` | Not used. |
| `session_id` | `None` | Not used. |

## Result

`search()` returns a list of `mediavocab.Release` objects.
Each object is one stream of one channel.
The converter `station_to_releases` of `radiosoma` makes these objects.

- `release.work.title` is the channel name.
- `release.work.media_type` is `RADIO`.
- `release.work.content_genres` holds the genres of the channel.
- `release.uri` is the URL that SomaFM gives for the stream in its channel list.
- `release.codec`, `release.container` and `release.bitrate` describe the stream.
- `release.image` is the picture of the channel.
- `release.match_confidence` is the score. See [What a search returns](search.md).

## Errors

The plugin keeps no copy of the channel list.
When the download fails, `search()` writes the error to the log and returns an empty list.
When the conversion of one channel fails, the plugin logs the error and continues with the next channel.

---

[← Prev](search.md) · [Home](index.md)
