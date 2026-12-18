import networkx as nx
from nltk import bigrams as find_bigrams, word_tokenize, sent_tokenize, trigrams as find_trigrams
import textwrap
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib as mpl
mpl.rcParams.update({'font.size': 14})
from sqlalchemy import create_engine, desc, func, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import functions
from sklearn.feature_extraction.text import TfidfVectorizer
import random

import make_tfidf_tables 
import numpy as np
import pandas as pd
import os
import sys
from config import(
    RESOLUTION,
    TOP_N,
    n_terms_for_table as n_terms,
    N_INITIAL_COMMUNITIES,
    N_TFIDF_LABEL,
    extra_colors,
    before_color,
    after_color,
    MIN_COMMUNITY_PAPERS,
    tables_dests,
    graph_dests,
    stop,
    delete_title,
    background_color,
    text_color
)

sys.path.append(
    os.path.join(
        os.path.dirname(os.path.realpath(__file__)),
        '../database'
    )
)
from models import Paper, Author, SessionFactory, Citation


engine = create_engine(
    "sqlite:///input/papers.db",
)
SessionFactory = sessionmaker(bind=engine)


def generate_color_map(terms, column):
    color_map_for_authorship_community = {
        'pertinent symbolic': extra_colors[1],
        'business organizations': extra_colors[2],
        'multimodal': extra_colors[3],
        'ethical': before_color,
        'democracy': after_color,
        'claim': extra_colors[4]
    }
    loftus_community_for_citation = 'subthemes'
    colors = []
    if column == 'citation_community':
        for i, term in enumerate(terms):
            if term == loftus_community_for_citation:
                colors.append(before_color)
            else:
                colors.append(extra_colors[i%len(extra_colors)])
    elif column == 'community':
        # authorship
        for i, term in enumerate(terms):
            colors.append(
                color_map_for_authorship_community.get(
                    term,
                    extra_colors[i%len(extra_colors)]
                )
            )
    else:
        raise ValueError()

    return colors
        

def cleanup():
    """Must be run the first time that networks are made"""
    session = SessionFactory()
    delete_papers = session.query(Paper).filter(
        func.lower(Paper.title)==delete_title.lower()
    ).all()
    assert(len(delete_papers) in (22, 0))
    [session.delete(p) for p in delete_papers]
    session.commit()

def label_papers_by_community(resolution=RESOLUTION):
    #cleanup()
    session = SessionFactory()
    G = nx.Graph()
    G.add_nodes_from([
        p.doi for p in session.query(Paper).all()
    ])
            
    for j, author in enumerate(session.query(Author).all()):
        if j % 5000 == 0:
            print(j)
        for i, paper1 in enumerate(author.papers):
            for paper2 in author.papers[i+1:]:
                G.add_edge(paper1.doi, paper2.doi)
                
    G_final = nx.Graph()
    G_final.add_nodes_from([
        p.doi for p in session.query(Paper).all()
    ])
    for u, v in G.edges():
        G_final.add_edge(
            u,
            v,
            weight = 1 / (G.degree[u] * G.degree[v])
        )
                           
    communities = nx.algorithms.community.louvain_communities(   
        G_final,
        resolution=resolution
    )
    
    for i, community in enumerate(communities):
        for doi in community:
            
            paper = session.query(Paper).filter(
                Paper.doi==doi
            ).one()
            paper.community = i
            session.add(paper)
            
    session.commit()

def community_tfidf(n=1):
    session = SessionFactory()
    texts = (
        session.query(
            functions.concat(
                Paper.title,
                ' ',
                Paper.abstract,
            )
        ).
        group_by(Paper.community).
        order_by(Paper.community)
    ).all()

    texts = [
        ' '.join(str(text[0]).split()).lower()
        for text in texts 
    ]
    vectorizer = TfidfVectorizer(
        stop_words=stop,
        ngram_range=(1,2),
    )
    X = vectorizer.fit_transform(texts)
    terms = np.array(vectorizer.get_feature_names_out())

    scored = vectorizer.transform(texts)
    scores_array = scored.toarray()
    results = []

    for row in scores_array:
        word_scores = [
            (terms[i], row[i])
            for i in np.where(row > 0)[0]
        ]
        word_scores_sorted = sorted(
            word_scores,
            key=lambda x: x[1],
            reverse=True
        )
        results.append([
            w[0] for w in word_scores_sorted
        ])

    return results

def make_graph(
        community_col='community',
        top_n=5,
        relabel=False,
        min_group_count=MIN_COMMUNITY_PAPERS,
        n_initial_communities=N_INITIAL_COMMUNITIES
):
    def make_label(terms, n=2):
        label = ''
        for i, term in enumerate(terms):
            if i == n:
                label = f'{label}\n'
            label = f'{label}{term}, '            
        return label[:-2]
            
    # if relabel is True:
    #     label_papers_by_community()
        
    session = SessionFactory()
    years = session.execute(text('select distinct year from paper'))
    years = [y[0] for y in years]
    communities = []
    for year in years:
        annual_comm = (
            session.query(
                getattr(Paper, community_col),
                functions.count(Paper.doi),
            ).
            filter(Paper.year==int(year)).                
            group_by(getattr(Paper, community_col)).
            having(
                functions.count(Paper.doi) > min_group_count
            ).
            order_by(
                desc(functions.count(Paper.doi)),
            ).
            limit(100)
        ).all()
        communities.extend([
            c[0] for c in annual_comm[:top_n]
        ])
        
    communities = list(set(communities))
    data = {}
    papers = (
        session.query(
            getattr(Paper, community_col),
            Paper.year
        ).
        filter(
            getattr(Paper, community_col).
            in_(communities)
        )
    ).all()
    
    df = pd.DataFrame(papers)
    df.columns = ('community', 'year')

    community_to_tfidf = community_tfidf()
    community_to_bigrams = list(
        community_ngrams(community_col=community_col,
                         ngram_finder=find_bigrams)
    )
    community_to_trigrams = list(
        community_ngrams(community_col=community_col,
                         ngram_finder=find_trigrams)
    )
    
    plotdf = df.groupby('year').apply(
        lambda X: pd.Series({
            community: len(X[X.community==community])
            for community in communities
        })
    )
    terms = []
    for i, column in enumerate(plotdf.columns):
        if column not in communities:
            del plotdf[column]
        else:
            terms.append(community_to_tfidf[column][0])
            new_name =': '.join(
                (
                    str(int(plotdf.columns[i])),
                    make_label([
                        tfidf
                        for tfidf in community_to_tfidf[column]
                    ][:N_TFIDF_LABEL])
                )
            )
            plotdf.rename(
                columns={
                    plotdf.columns[i]: f'#{new_name}'
                },
                inplace=True
            )

    fig, ax = plt.subplots(figsize=(6,6))
    fig.patch.set_facecolor(background_color)
    plotdf.plot(        
        kind="area",
        stacked=True,
        color=generate_color_map(terms, community_col),
        ax=ax,
        xlabel='Year',
        ylabel='Number of papers',
    )
    ax = config_ax(ax)
    fig.savefig(f'output/{community_col}_communities_1.pdf')
    tables = []
    tfidf_table = pd.DataFrame({
        'Community': [
            c for c in communities
        ],
        f'TF-IDF (unigram-trigram)': [
            ', '.join(community_to_tfidf[c][:n_terms])
            for c in communities
        ]
        # f'Top bigrams': [
        #     ', '.join(community_to_bigrams[c][:n_terms])
        #     for c in communities
        # ],
        # f'Top trigrams': [
        #     ', '.join(community_to_trigrams[c][:n_terms])
        #     for c in communities
        # ],
    })
    tables.append(tfidf_table)
    
    with open(tables_dests[0], 'w') as f:
        f.write(
            tfidf_table.to_latex(index=False)
        )
        
    # ============= #
    # TODO: lots of repeated code below
    # that should be consolidated.
    # It runs the same analysis as above
    # but on a single year
    # ============= #

    all_communities = communities[:]
    
    communities = []
    year = 2023
    annual_comm = (
        session.query(
            getattr(Paper, community_col),
            functions.count(Paper.doi),
        ).
        filter(Paper.year==int(year)).                
        group_by(getattr(Paper, community_col)).
        having(
            functions.count(Paper.doi)
            >
            min_group_count
        ).
        order_by(
            desc(functions.count(Paper.doi)),
        )
    ).all()

    communities.extend([
        c[0] for c in annual_comm
    ])
    all_communities.extend(communities)
    communities = communities[:n_initial_communities]
    communities = list(set(communities))
    data = {}
    papers = session.query(
        getattr(Paper, community_col),
        Paper.year
    ).filter(getattr(Paper, community_col).in_(communities)).all()
    
    df = pd.DataFrame(papers)
    df.columns = ('community', 'year')

    community_to_tfidf = community_tfidf()
    community_to_bigrams = list(
        community_ngrams(community_col=community_col,
                         ngram_finder=find_bigrams)
    )
    community_to_trigrams = list(
        community_ngrams(community_col=community_col,
                         ngram_finder=find_trigrams)
    )

    
    fig, ax = plt.subplots(figsize=(6,6))
    fig.patch.set_facecolor(background_color)

    plotdf = df.groupby('year').apply(
        lambda X: pd.Series({
            community: len(X[X.community==community])
            for community in communities
        })
    )
    terms = []
    for i, column in enumerate(plotdf.columns):
        if column not in communities:
            del plotdf[column]
        else:
            terms.append(community_to_tfidf[column][0])
            new_name =': '.join(
                (
                    str(int(plotdf.columns[i])),
                    make_label([
                        tfidf
                        for tfidf in community_to_tfidf[column]
                    ][:N_TFIDF_LABEL])
                )
            )
            plotdf.rename(
                columns={
                    plotdf.columns[i]: f'#{new_name}'
                },
                inplace=True
            )            
    
    plotdf.plot(        
        kind="area",
        stacked=True,
        color=generate_color_map(terms, community_col),
        ax=ax,
        xlabel='Year',
        ylabel='Number of papers',
        
    )
    ax = config_ax(ax)
    fig.savefig(f'output/{community_col}_communities_2.pdf')

    
    # ==== tfidf tables ==== #
    
    tfidf_table = pd.DataFrame({
        'Community': [
            c for c in communities
        ],
        f'TF-IDF (unigram-trigram)': [
            ', '.join(community_to_tfidf[c][:n_terms])
            for c in communities
        ],
        # f'Top bigrams': [
        #     ', '.join(community_to_bigrams[c][:n_terms])
        #     for c in communities
        # ],
        # f'Top trigrams': [
        #     ', '.join(community_to_trigrams[c][:n_terms])
        #     for c in communities
        # ],
    })
    tables.append(tfidf_table)
    
    with open(tables_dests[1] + community_col, 'w') as f:
        f.write(
            tfidf_table.to_latex(index=False)
        )

    tables = pd.concat([tables[0], tables[1]])
    tables = tables.drop_duplicates()
    with open(tables_dests[2] + community_col, 'w') as f:
        f.write(
            tables.to_latex(index=False)
        )

    make_tfidf_tables.main(
        community_col=community_col,
        target_communities=all_communities,
        nterms=7
    )

def config_ax(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_facecolor(background_color)
    ax.tick_params(colors=text_color)
    ax.xaxis.label.set_color(text_color)
    ax.yaxis.label.set_color(text_color)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1])    
    leg = ax.get_legend()    
    leg.get_frame().set_facecolor(background_color)
    leg.get_frame().set_edgecolor(background_color)
    leg.get_frame().set_edgecolor(background_color)
    leg.get_frame().set_alpha(0)
    for text in leg.get_texts():
        text.set_color(text_color)
        text.set_fontsize(12)
    for spine in ax.spines.values():
        spine.set_color(text_color)

    ax.set_xlabel("Year", fontsize=14)
    ax.set_ylabel("# of Papers", fontsize=14)
    ax.tick_params(labelsize=14)
    return ax

def community_ngrams(community_col='community', ngram_finder=None):
    if ngram_finder is None:
        ngram_finder = find_bigrams
        
    session = SessionFactory()
    texts = (
        session.query(
            functions.concat(
                Paper.title,
                ' ',
                Paper.abstract,
            )
        ).
        group_by(getattr(Paper, community_col)).
        order_by(getattr(Paper, community_col))
    ).all()
    
    for text in texts:
        text = text[0]
        result = ngram_finder(word_tokenize(text.lower()))
        bigrams = []
        for bg in result:
            if any([
                word in stop for word in bg
            ]) or any([
                not word.isalpha() for word in bg                
            ]):
                continue            
            bigrams.append(' '.join(bg))
            
        bigrams = sorted(
            ((s, bigrams.count(s)) for s in set(bigrams)), 
            key=lambda x: -x[1]
        )
        yield [b[0] for b in bigrams]

        
def label_papers_by_citation_community(resolution=RESOLUTION):
    session = SessionFactory()
    G = nx.Graph()
    G.add_nodes_from([
        p.doi for p in session.query(Paper).all()
    ])            
    for j, citation in enumerate(session.query(Citation).all()):
        if j % 5000 == 0:
            print(j)
        G.add_edge(
            citation.citing_paper_doi,
            citation.cited_paper_doi
        )fg




        
    communities = nx.algorithms.community.louvain_communities(   
        G,
        resolution=resolution
    )
    
    for i, community in enumerate(communities):
        for doi in community:            
            paper = session.query(Paper).filter(
                Paper.doi==doi
            ).one()
            paper.citation_community = i
            session.add(paper)
            
    session.commit()


if __name__ == '__main__':
    make_graph(
        community_col='citation_community',
        top_n=TOP_N,
        n_initial_communities=N_INITIAL_COMMUNITIES,
        relabel=False
    )
    #label_papers_by_citation_community()
            
        
        
