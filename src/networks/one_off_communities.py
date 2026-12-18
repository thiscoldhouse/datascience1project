from config import(
    background_color,
    before_color,
    before_color,
    text_color
)
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.ticker import MaxNLocator
from matplotlib.ticker import MultipleLocator
mpl.rcParams.update({'font.size': 18})
import os
import sys
sys.path.append(
    os.path.join(
        os.path.dirname(os.path.realpath(__file__)),
        '../database'
    )
)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Paper, Author, SessionFactory


engine = create_engine(
    "sqlite:///input/papers.db",
)
SessionFactory = sessionmaker(bind=engine)

def reformat_title(title, n=4):
    new_title = ''
    for i, word in enumerate(title.split()):
        if i > 0 and i%n == 0:
            new_title = f'{new_title}\n{word}'
        else:
            new_title = f'{new_title} {word}'

    return new_title.strip()


def axconfig(ax, label):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_facecolor(background_color)
    ax.tick_params(colors=text_color)
    ax.xaxis.label.set_color(text_color)
    ax.yaxis.label.set_color(text_color)
    
    for spine in ax.spines.values():
        spine.set_color(text_color)
            
    ax.set_xlabel("Year", fontsize=15)
    ax.set_ylabel("# of Papers", fontsize=15)
    ax.tick_params(labelsize=13)
    ax.text(
        -0.1, 1.1, label, transform=ax.transAxes,
        fontsize=14, fontweight='bold', va='top'
    )


def make_graph1(community=4645, fig=None, ax=None):
    if fig is None:
        fig, ax = plt.subplots()
    
    dest = f'output/{community}.pdf'
    session = SessionFactory()
    papers = session.query(Paper).filter(
        Paper.community==community
    ).all()
    papers = sorted(
        papers,
        key=lambda p: p.year
    )

    counts = pd.Series([
        p.year for p in papers
    ]).value_counts().sort_index()
    counts.plot(
        ax=ax,
        color=text_color,
        marker='o',
        markersize=5,
        markerfacecolor=text_color,
        markeredgecolor=text_color,
        markeredgewidth=0.5,
        legend=False,
        lw=3
    )
    
    ax.annotate(
        reformat_title(papers[0].title, n=2),
        xy=(papers[0].year, len([
            p for p in papers if p.year==papers[0].year
        ])),
        xytext=(-10, 100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[1].title),
        xy=(papers[1].year, len([
            p for p in papers if p.year==papers[1].year
        ])),
        xytext=(-95, 200),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[2].title, n=3),
        xy=(papers[2].year, len([
            p for p in papers if p.year==papers[2].year
        ])),
        xytext=(-35, 100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )

    ax.annotate(
        reformat_title(papers[10].title, n=2),
        xy=(papers[10].year, len([
            p for p in papers if p.year==papers[10].year
        ])),
        xytext=(18, -10),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[22].title,n=2),
        xy=(papers[22].year, len([
            p for p in papers if p.year==papers[22].year
        ])),
        xytext=(-40, 50),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    axconfig(ax, f'Community #{community}')



def make_graph2(community=1085, fig=None, ax=None):
    dest = f'output/{community}.pdf'
    session = SessionFactory()
    papers = session.query(Paper).filter(
        Paper.community==community
    ).all()
    papers = sorted(
        papers,
        key=lambda p: p.year
    )
    counts = pd.Series([
        p.year for p in papers
    ]).value_counts().sort_index()
    counts.plot(
        ax=ax,
        color=text_color,
        marker='o',
        markersize=5,
        markerfacecolor=text_color,
        markeredgecolor=text_color,
        markeredgewidth=0.5,
        legend=False,
        lw=3
    )
    
    ax.annotate(
        reformat_title(papers[0].title, n=2),
        xy=(papers[0].year, len([
            p for p in papers if p.year==papers[0].year
        ])),
        xytext=(-5, 50),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[1].title),
        xy=(papers[1].year, len([
            p for p in papers if p.year==papers[1].year
        ])),
        xytext=(-40, 190),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[2].title, n=3),
        xy=(papers[2].year, len([
            p for p in papers if p.year==papers[2].year
        ])),
        xytext=(-12, 90),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )

    # ax.annotate(
    #     reformat_title(papers[10].title),
    #     xy=(papers[10].year, len([
    #         p for p in papers if p.year==papers[10].year
    #     ])),
    #     xytext=(60, -20),
    #     textcoords='offset points',
    #     arrowprops=dict(arrowstyle='->', color=before_color),
    #     fontsize=9,
    #     color=text_color
    # )
    ax.annotate(
        reformat_title(papers[22].title,n=3),
        xy=(papers[22].year, len([
            p for p in papers if p.year==papers[22].year
        ])),
        xytext=(5, -85),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    ax.annotate(
        reformat_title(papers[-2].title, n=3),
        xy=(papers[-2].year, len([
            p for p in papers if p.year==papers[-2].year
        ])),
        xytext=(-180, 100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    axconfig(ax, f'Community #{community}')


def make_graph3(community=1432, fig=None, ax=None):
    dest = f'output/{community}.pdf'
    session = SessionFactory()
    papers = session.query(Paper).filter(
        Paper.community==community
    ).all()
    papers = sorted(
        papers,
        key=lambda p: p.year
    )
    counts = pd.Series([
        p.year for p in papers
    ]).value_counts().sort_index()
    counts.plot(
        ax=ax,
        color=text_color,
        marker='o',
        markersize=5,
        markerfacecolor=text_color,
        markeredgecolor=text_color,
        markeredgewidth=0.5,
        legend=False,
        lw=3
    )
    ax.set_ylim(bottom=0)
    ax.annotate(
        reformat_title(papers[0].title, n=2),
        xy=(papers[0].year, len([
            p for p in papers if p.year==papers[0].year
        ])),
        xytext=(0, -100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[10].title, n=2),
        xy=(papers[10].year, len([
            p for p in papers if p.year==papers[10].year
        ])),
        xytext=(-20, 80),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    # ax.annotate(
    #     reformat_title(papers[20].title, n=3),
    #     xy=(papers[20].year, len([
    #         p for p in papers if p.year==papers[20].year
    #     ])),
    #     xytext=(0, 100),
    #     textcoords='offset points',
    #     arrowprops=dict(arrowstyle='->', color=before_color),
    #     fontsize=9,
    #     color=text_color
    # )

    ax.annotate(
        reformat_title(papers[30].title, n=3),
        xy=(papers[30].year, len([
            p for p in papers if p.year==papers[30].year
        ])),
        xytext=(50, -150),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[-100].title,n=4),
        xy=(papers[-100].year, len([
            p for p in papers if p.year==papers[-100].year
        ])),
        xytext=(-10, 10),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[-90].title,n=4),
        xy=(papers[-90].year, len([
            p for p in papers if p.year==papers[-90].year
        ])),
        xytext=(-30, -50),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    ax.annotate(
        reformat_title(papers[-20].title,n=3),
        xy=(papers[-20].year, len([
            p for p in papers if p.year==papers[-20].year
        ])),
        xytext=(-65, -130),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    ax.annotate(
        reformat_title(papers[-2].title,n=2),
        xy=(papers[-2].year, len([
            p for p in papers if p.year==papers[-2].year
        ])),
        xytext=(-50, -115),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    axconfig(ax, f'Community #{community}')
        
def make_graph4(community=6075, fig=None, ax=None):
    if fig is None:
        fig, ax = plt.subplots()
    dest = f'output/{community}.pdf'
    session = SessionFactory()
    papers = session.query(Paper).filter(
        Paper.community==community
    ).all()
    papers = sorted(
        papers,
        key=lambda p: p.year
    )
    counts = pd.Series([
        p.year for p in papers
    ]).value_counts().sort_index()
    counts.plot(
        ax=ax,
        color=text_color,
        marker='o',
        markersize=5,
        markerfacecolor=text_color,
        markeredgecolor=text_color,
        markeredgewidth=0.5,
        legend=False,        
        lw=3
    )
    
    ax.annotate(
        reformat_title(papers[0].title, n=3),
        xy=(papers[0].year, len([
            p for p in papers if p.year==papers[0].year
        ])),
        xytext=(0, 20),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[10].title),
        xy=(papers[10].year, len([
            p for p in papers if p.year==papers[10].year
        ])),
        xytext=(-90, 100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    ax.annotate(
        reformat_title(papers[20].title),
        xy=(papers[20].year, len([
            p for p in papers if p.year==papers[20].year
        ])),
        xytext=(-120, 150),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )

    ax.annotate(
        reformat_title(papers[30].title, n=2),
        xy=(papers[30].year, len([
            p for p in papers if p.year==papers[30].year
        ])),
        xytext=(-15, 95),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    # ax.annotate(
    #     reformat_title(papers[-100].title,n=4),
    #     xy=(papers[-100].year, len([
    #         p for p in papers if p.year==papers[-100].year
    #     ])),
    #     xytext=(-260, 50),
    #     textcoords='offset points',
    #     arrowprops=dict(arrowstyle='->', color=before_color),
    #     fontsize=9,
    #     color=text_color
    # )
    ax.annotate(
        reformat_title(papers[-90].title,n=4),
        xy=(papers[-90].year, len([
            p for p in papers if p.year==papers[-90].year
        ])),
        xytext=(-15, 18),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    ax.annotate(
        reformat_title(papers[-20].title,n=3),
        xy=(papers[-20].year, len([
            p for p in papers if p.year==papers[-20].year
        ])),
        xytext=(-20, -100),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    ax.annotate(
        reformat_title(papers[-2].title,n=3),
        xy=(papers[-2].year, len([
            p for p in papers if p.year==papers[-2].year
        ])),
        xytext=(-70, -200),
        textcoords='offset points',
        arrowprops=dict(arrowstyle='->', color=before_color),
        fontsize=9,
        color=text_color
    )
    
    axconfig(ax, f'Community #{community}')

    
if __name__ == '__main__':
    ## for big plot
    fig, axes = plt.subplots(2, 2, figsize=(12, 11))
    fig.patch.set_facecolor(background_color)
    make_graph1(fig=fig, ax=axes[0][0])
    make_graph2(fig=fig, ax=axes[0][1])
    make_graph3(fig=fig, ax=axes[1][0])
    make_graph4(fig=fig, ax=axes[1][1])
    make_graph1()
    plt.tight_layout(h_pad=2.0)
    fig.savefig('output/one-offs.pdf')

    ## for big vertical plot
    # fig, axes = plt.subplots(3, 1, figsize=(6,16))
    # [
    #     ax.xaxis.set_major_locator(MultipleLocator(2))
    #     for ax in axes
    # ]    
    # fig.patch.set_facecolor(background_color)
    # make_graph1(fig=fig, ax=axes[0])
    # make_graph2(fig=fig, ax=axes[1])
    # make_graph3(fig=fig, ax=axes[2])
    
    # plt.tight_layout()
    # fig.savefig('output/one-offs-vertical.pdf')

    # # for individual plots    
    # fig, ax = plt.subplots(figsize=(7,6))
    # fig.patch.set_facecolor(background_color)
    # make_graph1(fig=fig, ax=ax)    
    # plt.tight_layout()
    # ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    # fig.savefig('output/4645.pdf')

    # fig, ax = plt.subplots(figsize=(7,6))
    # fig.patch.set_facecolor(background_color)    
    # make_graph2(fig=fig, ax=ax)
    # plt.tight_layout()
    # ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    # fig.savefig('output/1085.pdf')

    # fig, ax = plt.subplots(figsize=(7,6))
    # fig.patch.set_facecolor(background_color)        
    # make_graph3(fig=fig, ax=ax)
    # plt.tight_layout()
    # ax.xaxis.set_major_locator(MaxNLocator(integer=True))    
    # fig.savefig('output/1432.pdf')

    # fig, ax = plt.subplots(figsize=(7,6))
    # fig.patch.set_facecolor(background_color)        
    # make_graph4(fig=fig, ax=ax)
    # plt.tight_layout()
    # ax.xaxis.set_major_locator(MaxNLocator(integer=True))    
    # fig.savefig('output/6075.pdf')        
    
    
