sqlite3  -markdown  ../database/output/papers.db < most_cited.sql > output/most_cited.md
pandoc -o output/most_cited.tex output/most_cited.md
