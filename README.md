# Skill Gap Analyzer

Give it a CV and a folder of job ads. It tells you which requested skills you already show, which ones are missing, and which gap to close first.

![Skills in demand and gaps for the sample data](docs/sample_chart.png)

The CV and job ads in this repository are fictional. See the [full sample report](docs/sample_report.md).

## Run it

You need Python 3.10 or later.

```bash
git clone https://github.com/fmarazi/skill-gap-analyzer
cd skill-gap-analyzer
pip install -r requirements.txt
python -m skillgap data/cv_sample.md data/jobs --chart chart.png
```

To use your own files, save your CV and the job ads as `.txt` or `.md`. Files whose names start with `my_` are ignored by Git, so your CV stays on your computer.

## How it works

1. A [skill list](skillgap/taxonomy.json) holds 26 skills and their aliases in English and French (for example, `Kobo` and `XLSForm` both count as KoboToolbox).
2. The program finds these terms in each text. It ignores case and accents and only matches whole terms.
3. Missing skills are ranked by the number of ads that ask for them.
4. The match score is the share of all skill requests that the CV covers, so a skill requested by three ads counts three times.

## Limits

- It only finds skills that are in the list. Add your own in `taxonomy.json`, or pass another file with `--taxonomy`.
- It does not understand context: "no Python needed" still counts as Python.
- It does not tell required skills from optional ones, or measure skill level.

## Next steps

- Read PDF and Word files
- Separate required skills from optional ones
- Suggest new skills for the list from a larger set of ads

## Tests

```bash
python -m pytest
```

## License

[MIT](LICENSE)
