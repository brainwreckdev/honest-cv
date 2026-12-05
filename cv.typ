// CV source. Replace the example content below with your own; the layout lives in style.typ.
// Build: ./build.sh (macOS, Linux) or .\build.ps1 (Windows). See docs/writing-cv.md.
//
// Convention: mark anything unverified with a `// CONFIRM ...` comment and anything
// missing with `// TODO ...`, so open questions are easy to find before sending.

#import "style.typ": *
#show: cv.with(name: "Alex Example") // your name here too: it goes into the page footer and the PDF's title

#header[Alex Example][
  #icon-pin~City, Country · Work authorisation, if it matters for the reader \
  #icon-phone~+00 000 000 000
  #h(10pt)
  #icon-mail~#link("mailto:alex@example.com")[alex\@example.com]
  #h(10pt)
  #icon-linkedin~#link("https://www.linkedin.com/in/example")[LinkedIn]
  #h(10pt)
  #icon-github~#link("https://github.com/example")[GitHub]
  #h(10pt)
  #icon-link~#link("https://example.com")[example.com]
]

#section[Summary]
Two or three sentences: what you are, how many years, in which sectors, and the one result you are proudest of. Name real employers and a real number; leave out adjectives such as "passionate".

#section[Skills]
#skill[Languages][Python, SQL, …]
#skill[Data and ML][pandas, Polars, …]
#skill[Cloud and databases][AWS, PostgreSQL, …]
#skill[Backend and tooling][FastAPI, Docker, Git, …]

#section[Experience]

#entry[Job Title][Company, City, Country][Jan 2024 – Present]
- *What you built:* what it was, for whom, and what changed as a result, with a number.
- *Second result:* from X to Y, used by N people.
- *Tech Stack:* the tools you actually used in this role.

// One job with two teams: a subentry for each. `lead` greys the part of the title that only
// says where the team sits. A `bar:` can show when in the job it was
// (docs/writing-cv.md).
#entry[Previous Job Title][Previous Company, City, Country][Mar 2019 – Dec 2023]
#subentry[#lead[Product] · Later team][Aug 2021 – Dec 2023]
- One or two bullets in the same pattern.
#subentry[#lead[Product] · Earlier team][Mar 2019 – Jul 2021]
- What you did there, with a number.
#tech[The tools of the whole job, Python, PostgreSQL]

// Older jobs in one line each: the entry carries the overall dates, each row its own.
#entry[Job Title][Earlier][2014 – 2019]
#row(sub: true)[*Employer:* what you did there; main tools][2017 – 2019]
#row(sub: true)[*Earlier employer:* what you did there; main tools][2014 – 2017]

#section[Education]

#entry[Degree, Field][University, City, Country][Jun 2020]
Thesis or one line worth knowing. Keep it short.

#section[Certifications]
#row[Certificate name — Issuer][Apr 2025]
#row[Another certificate — Issuer][Feb 2024]

#section[Languages]
English (C1), Another language (B2).

// Optional small print, for example a consent clause required in some countries.
// #footnote-line[I consent to the processing of my personal data included in this document for the purposes of the current and future recruitment processes.]
