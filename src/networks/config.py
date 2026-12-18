RESOLUTION = 1
TOP_N = 2
n_terms_for_table = 20
N_INITIAL_COMMUNITIES = 10
N_TFIDF_LABEL = 1
MIN_COMMUNITY_PAPERS = 10
tables_dests = (
    'output/tables0.tex',
    'output/tables1.tex',
    'output/tables-all.tex'
)
graph_dests = (
    'output/communities-graph.pdf',
    'output/first-communities.pdf'
)

from nltk.corpus import stopwords
stop = stopwords.words('english')
stop.extend((
    'elsevier', 'rights', 'reserved', 'mesh', 'taylor', 'francis', 'copyright', 'llc', 'bt', 'lftb', 'springer', 'ieee', 'information', 'misinformation', 'claimscan', 
))
stop = [w.lower() for w in stop]
delete_title = 'Medical misinformation: vet the message!'


# --------------- paper ----------- #

background_color = '#FFFFFF'
before_color = '#DB9D47'
after_color = "#8CC084"
text_color = 'black'
extra_colors = [
    '#6A041D',
    '#593C8F',
    '#435058',
    '#D8829D',
    '#EF3E36',
    '#E3D7FF',
    '#551B14',
    '#805D93',
    '#009DDC',
]



