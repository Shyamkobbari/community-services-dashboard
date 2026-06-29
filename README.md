# community-services-dashboard

I built this to practice connecting real data to the Claude API. The idea was simple — take a spreadsheet of nonprofit service data and have Claude write the kind of board update a program director would normally spend an hour doing manually.

## background

A lot of small nonprofits track their work in Excel but don't have anyone to turn that into something readable for leadership. This is a rough prototype of what that automation could look like — read the data, summarize the numbers, generate a plain-language update.

The data is sample data I put together to demo the concept. Not from a real org.

## what it does

- reads service request records from an Excel file
- calculates totals, averages, and breakdowns by category, region, and status
- sends a structured summary to Claude
- prints a board-ready stakeholder update

## setup

```bash
pip install anthropic openpyxl
export ANTHROPIC_API_KEY=your_key_here
python analyze.py
```

or pass your own file:

```bash
python analyze.py path/to/your_data.xlsx
```

Your Excel file needs a sheet called `Service_Data` with these columns:
`Date, Region, Service Category, Requests, People Served, Avg Response Hours, Follow-up Needed, Volunteer Hours, Priority, Status`

## example output

```
Reading Shyam_Kobbari_Community_Services_Dashboard.xlsx...

180 records loaded
Requests: 3830  |  Served: 5577
Avg response: 27.7h  |  Follow-up needed: 61.7%

Sending to Claude...
-------------------------------------------------------
This period, your teams reached 5,577 people through
3,830 service requests — a solid volume that reflects
steady demand across all five regions...
-------------------------------------------------------
```

## files

- `analyze.py` — main script
- `Shyam_Kobbari_Community_Services_Dashboard.xlsx` — sample data
- `requirements.txt` — dependencies

## author

Shyam Sundar Kobbari — [linkedin.com/in/shyam-sundar-kobbari](https://linkedin.com/in/shyam-sundar-kobbari)
