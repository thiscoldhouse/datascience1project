select doi, title, cites_count, abstract
from paper 
inner join (
	select cited_paper_doi, count(citing_paper_doi) as cites_count
	from citation
	group by cited_paper_doi
) as cites
on cites.cited_paper_doi = paper.doi
where cites.cites_count is not null and
      lower(abstract) like '%democracy%'
order by cites.cites_count desc
limit 100;
