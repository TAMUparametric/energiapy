# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import sys
from datetime import datetime
from pathlib import Path

sys.setrecursionlimit(10000)

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information
# These setting are specific to the package

project = 'Energia'
copyright = str(datetime.now().year)
author = 'Rahul Kakodkar, Efstratios N. Pistikopoulos'
release = '2.3.0'


html_logo = "_static/energia-logo-light.png"
html_title = "Energia"
html_theme_options = {
    "max_navbar_depth": 6,
    "repository_url": "https://github.com/TAMUparametric/energiapy",
    "logo": {
        "image_light": "_static/energia-logo-light.png",
        "image_dark": "_static/energia-logo-dark.png",
        "alt_text": "Energia home",
    },
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/TAMUparametric/energiapy",
            "icon": "fa-brands fa-github",
        },
        {
            "name": "PyPI",
            "url": "https://pypi.org/project/energiapy/",
            "icon": "https://img.shields.io/pypi/dw/energiapy",
            "type": "url",
        },
    ],
    # "announcement": (
    #     "⚠️Energia 2.x is a beta release. It is not compatible with Energia 1.x⚠️"
    # ),
    "path_to_docs": "docs",
    "repository_branch": "main",
    "use_edit_page_button": True,
    "use_source_button": True,
    "use_issues_button": True,
    "use_repository_button": True,
    "use_download_button": True,
    # sidenotes are put using the format [^sn1]
    # [^sn1]: text for sidenote 1
    "use_sidenotes": True,
    "launch_buttons": {
        "thebe": True,
        "binderhub_url": "https://mybinder.org",
        "colab_url": "https://colab.research.google.com/",
        "notebook_interface": "classic",  # or "jupyterlab"
        "binder_branch": "main",
        "path_to_docs": "docs/",
        # "deepnote_url": "https://deepnote.com",
    },
}

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration
# These settings can be be copy pasted and are not package specific

master_doc = 'index'


extensions = [
    # Allows executing and rendering Jupyter notebooks using MyST-NB
    # Example:
    # .. jupyter-execute::
    #    print("Hello from a notebook cell")
    "myst_nb",
    # Automatically documents Python modules from docstrings
    # Example: .. automodule:: my_package.mymodule
    "sphinx.ext.autodoc",
    # Allows cross-referencing objects in other projects
    # Example: :ref:`python:os.path` (links to Python stdlib docs)
    "sphinx.ext.intersphinx",
    # Adds links to highlighted source code for documented Python objects
    # Example: [source] links next to classes/functions
    "sphinx.ext.viewcode",
    # Generates summary tables for modules/classes/functions
    # Often used with autosummary_generate=True in conf.py
    "sphinx.ext.autosummary",
    # Adds a "copy" button to code blocks for easy copy-paste
    "sphinx_copybutton",
    # Enables Thebe live code cells in the docs
    # Example: .. jupyter-execute:: (cells become live in HTML)
    "sphinx_thebe",
    # Adds collapsible toggle buttons for content (like details/summary)
    # Example:
    # .. toggle::
    #    Hidden content here
    "sphinx_togglebutton",
    # Add support for bibliographies and citations using .bib files
    # Example usage: :cite:`doe2020`
    "sphinxcontrib.bibtex",
    # Include TODO notes in your docs without breaking the build
    # Example: .. todo:: Add more examples for the API
    "sphinx.ext.todo",
    # Provides design components like cards, grids, buttons, alerts
    # Example: .. card:: This is a card with some text.
    "sphinx_design",
    # Automatically include and display example scripts or notebooks
    # Example: .. example-code:: examples/example_script.py
    "sphinx_examples",
    # Adds tabbed content for side-by-side examples
    # Example:
    # .. tabs::
    #    .. tab:: Python
    #       print("Hello World")
    #    .. tab:: Bash
    #       echo "Hello World"
    "sphinx_tabs.tabs",
    # Adds Open Graph metadata for social sharing (Twitter, LinkedIn, etc.)
    # Example config:
    # ogp_site_url = "https://mydocs.example.com/"
    # ogp_image = "https://mydocs.example.com/logo.png"
    "sphinxext.opengraph",
]

myst_enable_extensions = [
    # Support for LaTeX math environments like \begin{equation}...\end{equation}
    "amsmath",
    # Enable definition lists (key : value syntax)
    # Example:
    # Term
    #   Definition
    "deflist",
    # Render admonitions (notes, warnings, tips) in HTML
    # Example: !!! note "Tip"
    "html_admonition",
    # Enable images in HTML output with extended Markdown syntax
    # Example: ![alt text](image.png)
    "html_image",
    # Automatically convert URLs into links
    # "linkify",
    # Support $...$ inline math and $$...$$ display math
    "dollarmath",
    # Support colon-fenced code blocks
    # Example:
    # :::python
    # print("Hello")
    "colon_fence",
    # Improve quotation marks in rendered HTML (smart quotes)
    "smartquotes",
    # Enable text replacements, like (C) → ©
    "replacements",
    # Enable substitution syntax for custom placeholders
    # Example: {substitution_name}
    "substitution",
]

add_module_names = False

autosummary_context = {
    "skip_module_names": True,
}



exclude_patterns = [
    '_build',
    'validation/ahc/README.md',
    'plotting-release.md',
    'examples/case_studies/validation.rst',
    'examples/case_studies/lignin_supply_chain.ipynb',
    'Thumbs.db',
    '.DS_Store',
    'jupyter_execute',
    '**.ipynb_checkpoints',
]

autosummary_generate = True
autosummary_imported_members = False
autodoc_inherit_docstrings = True
autodoc_default_options = {
    'members': True,
    'ignore-module-all': True,
    'undoc-members': True,
    'show-inheritance': True,
    'inherited-members': True,
}
autodoc_member_order = 'bysource'

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

# myst_nb registers the myst-nb parser for both Markdown and notebooks.
source_suffix = {".rst": 'restructuredtext', ".md": 'myst-nb', ".ipynb": 'myst-nb'}

suppress_warnings = [
    "ref.python",  # suppress all ambiguous cross-reference warnings in Python domain
]

# thebe_config = {"codemirror-theme": "ayu-dark"} # does not work


# -----# Bibtex configuration-------------------------------------------------------
bibtex_bibfiles = ["refs.bib"]
bibtex_default_style = "unsrt"
# Keep generated references separate from legacy numeric publication anchors.
bibtex_bibliography_id = "references-{bibliography_count}"
bibtex_cite_id = "ref-{key}-{bibliography_count}"


# Display the operators that form Energia's modeling language, including
# inherited Energia operators on concrete components such as Resource.
_model_operators = {
    "__add__", "__call__", "__contains__", "__eq__", "__ge__", "__getitem__",
    "__gt__", "__iter__", "__le__", "__len__", "__lt__", "__mul__", "__neg__",
    "__radd__", "__rmul__", "__rsub__", "__rtruediv__", "__setitem__",
    "__sub__", "__truediv__",
}


def include_model_operator(app, what, name, obj, skip, options):
    if (
        what == "class"
        and name in _model_operators
        and getattr(obj, "__module__", "").startswith("energia.")
        and getattr(obj, "__doc__", None)
    ):
        return False
    return None


def page_navigation(app, pagename, templatename, context, doctree):
    """Use the document titles for both the site navigation and home links."""
    destinations = (
        ("tutorials/index", "Learn"),
        ("examples/case_studies/applications", "start with an existing model"),
        ("examples/case_studies/studies_from_papers", "read a case study"),
        ("publication_history", "understand the math"),
        ("api", "see what’s under the hood"),
    )
    context["energia_navigation"] = [
        (doc, app.env.titles[doc].astext(), phrase) for doc, phrase in destinations
    ]
    if pagename == app.config.root_doc:
        app.add_css_file("frontpage/home.css")
        app.add_js_file("frontpage/home.js", loading_method="defer")


def setup(app):
    app.connect("autodoc-skip-member", include_model_operator)
    app.connect("html-page-context", page_navigation)


# Import only local build configuration; package APIs come from the installation.
sys.path.insert(0, str(Path(__file__).resolve().parent / "_shared"))
from family_docs import configure

configure(globals(), Path(__file__).resolve().parent, incompatible=("vaelchi",))
globals()["html_static_path"].append("../tools/networks/assets/fonts")
globals()["html_css_files"].append("frontpage/header.css")
