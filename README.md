# DCMS spending dashboard

From the project folder, run the dashboard with Python 3. It opens in your default browser and uses the CSV and source PDFs in `data/`.

```sh
python3 dashboard.py --presenter "Your agreed presenter name"
```

Omit `--presenter` to display “To be confirmed”. Use `--no-open` to print the generated HTML path for manual opening.

Run the checks with `python3 -m unittest discover -s tests -v`.
