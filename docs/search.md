# What a search returns

<!-- agent-hint
covers: media types, title and genre match, the service name, languages, scores, pipeline rules
source: ovos_media_provider_somafm/__init__.py, ovos_media_provider_somafm/locale/, test/test_service_name.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page says which requests the plugin answers, which channels it returns and how it scores them.

## Media types

The plugin serves these media types: `radio`, `music`.
It also answers a query that has no media type or the type `generic`.
For each other media type it returns an empty list and downloads nothing.

## Match on a title or a genre

This section applies to a title that does not name SomaFM.

- The title must be a part of the channel name, the channel description or the DJ name.
  The case of the letters has no effect.
  A part of a word also matches.
- A genre tag in `content_genres` must be a part of the genre text of the channel.
  The case of the letters has no effect.
- A query with a title and genre tags gets each channel that matches the title or a tag.
- A query with no title and no genre tags matches all channels.

## A title that names SomaFM

The words `soma fm` and `somafm` name the service in each language.
The plugin removes these words from the title.
It also removes the radio words of the request language.
Then it reads the rest of the title:

- When the rest contains a channel name as whole words, the search returns that channel only.
  When two names match, the longest name wins.
- When the rest is empty, all channels match.
- When the rest has other words and the media type is `radio`, all channels match.
- When the rest has other words and the media type is not `radio`, the search returns nothing.

The genre tags of the query also apply to these channels.
The search returns the first `max_results` channels that match.
The default is 10.

The plugin removes the words from the title, not from the channel names.
So a request that names SomaFM does not select these channels by their full names:

- `SomaFM Live` and `SomaFM Specials`, because each name holds the name of the service.
- A channel such as `Synphaera Radio`, when the radio words of the request language include `radio`.

For `Synphaera Radio`, leave out the name of the service: `synphaera radio`.
The issue [A request that names SomaFM cannot select a channel whose name holds the word "SomaFM" or "Radio"](https://github.com/OpenVoiceOS/ovos-media-provider-somafm/issues/10) tracks this limit.

The tests of the repository use these titles with a list of 5 channels, so `all` means all 5 channels:

| Title | Media type | Channels | `match_confidence` |
|---|---|---|---|
| `soma fm` | `radio` | all | 0.9 |
| `soma fm radio` | `radio` | all | 0.9 |
| `radio soma fm` | `radio` | all | 0.9 |
| `groove salad on soma fm` | `radio` | Groove Salad | 0.9 |
| `groove salad classic on soma fm` | `radio` | Groove Salad Classic | 0.9 |
| `soma fm metal detector radio` | `radio` | Metal Detector | 0.9 |
| `bohemian rhapsody on soma fm` | `music` | none | none |
| `secret agent` | `radio` | Secret Agent | 0.0 |

## Languages

The plugin has word lists in `ovos_media_provider_somafm/locale/`.
The `somafm.voc` file holds the name of the service.
The `radio.voc` file holds the radio words.

| Language | Radio words |
|---|---|
| pt-PT | no file |
| pt-BR | no file |
| es-CO | no file |
| fr-FR | `radio`, `radio internet`, `web radio` |
| it-IT | no file |
| de-DE | no file |
| nl-NL | no file |
| da-DK | no file |
| kab | no file |
| hi-IN | no file |
| bn-IN | no file |
| mwr | no file |
| en-US | `internet radio`, `radio`, `web radio` |
| eu-ES | `internet irrati`, `irrati`, `web irrati` |
| gl-ES | `radio`, `radio de internet`, `radio web` |

For a language without a folder, the loader of `ovos-spec-tools` uses a near language when one exists.

## Number of results and scores

A search stops after `max_results` channels.
It keeps the order of the SomaFM channel list.
It returns one result for each stream of a channel.

When the title names SomaFM, each result has `match_confidence` 0.9.
In all other cases the plugin sets no score, and the value stays 0.0.

## In the OCP pipeline

These rules belong to `ovos-ocp-pipeline-plugin` 1.6.0a1 and later, not to this plugin.

- The pipeline asks this plugin about radio, news and music requests, and about requests without a type.
- The pipeline gives the words of the request as the title, without the play verb.
  A request that names only the media type has an empty title.
- A radio or news request can have a media word at its start or end, as in `secret agent radio`.
  The pipeline then searches a second time without that word.
  It takes 5 points off the score of each result of the second search.
  When both searches find the same stream, the higher score stays.
- The pipeline sets no `content_genres`.
- When the request names SomaFM, each result gets the score 90.
- A radio request with an empty title gives each channel the score 60.
- A music or news request with an empty title gives the score 0.
- When a result has no score and the title is not empty, the pipeline compares the channel name with the title.
- The pipeline removes a result below `min_score`.
  The default `mycroft.conf` sets `min_score` to 40.
- The pipeline keeps at most 50 results from one search of the plugin.
  One channel can have more than one stream, so a high `max_results` reaches this limit.

---

[← Prev](index.md) · [Home](index.md) · [Next →](python.md)
