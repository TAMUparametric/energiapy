# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import base64
import json
import sys
from datetime import datetime
from pathlib import Path

from docutils import nodes
from sphinx import addnodes

sys.setrecursionlimit(10000)

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information
# These setting are specific to the package

project = 'Energia'
copyright = str(datetime.now().year)
author = 'Rahul Kakodkar, Efstratios N. Pistikopoulos'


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
    '_static/frontpage/README.md',  # Asset provenance, including for non-HTML builds.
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


_navigation = (
    ("tutorials/index", "Tutorials", "Learn how to"),
    ("examples/case_studies/applications", "Built Models", "Start with an existing model"),
    ("examples/case_studies/studies_from_papers", "Case Studies", "Read a case study"),
    ("publication_history", "Publications", "Understand the math"),
    ("api", "API", "See what’s under the hood"),
)


def build_navigation(app, env):
    """Derive section membership and contextual links from the document tree."""
    def descendants(doc, visited=()):
        if doc in visited:
            return set()
        result = {doc}
        for child in env.toctree_includes.get(doc, ()):
            result.update(descendants(child, (*visited, doc)))
        return result

    def entries(doc):
        if doc not in env.found_docs:
            return []
        return [entry for tree in env.get_doctree(doc).findall(addnodes.toctree)
                for entry in tree["entries"] if entry[1] in env.found_docs]

    def link(doc, title=None, *, children=True, visited=()):
        if doc not in env.found_docs or doc in visited:
            return None
        return {
            "doc": doc,
            "title": title or env.titles[doc].astext(),
            "members": descendants(doc),
            "children": [link(child, label, visited=(*visited, doc))
                         for label, child in entries(doc)] if children else [],
        }

    def group(title, items, doc=None):
        return {"title": title, "doc": doc, "items": [item for item in items if item]}

    def groups(doc):
        result = []
        for tree in env.get_doctree(doc).findall(addnodes.toctree):
            heading = tree.get("caption", "")
            parent = tree.parent
            while parent and not isinstance(parent, nodes.section):
                parent = parent.parent
            if not heading and parent and isinstance(parent.parent, nodes.section):
                heading = parent[0].astext()
            result.append(group(heading, [link(child, title)
                                         for title, child in tree["entries"]]))
        return result

    lessons = (
        ("first_optimization_model", "Wind and a factory"),
        ("hydrogen_production", "Hydrogen production"),
        ("solar_optionality", "Solar and optionality"),
        ("hydrogen_storage", "Storage"),
        ("hydrogen_transportation", "Transportation"),
    )
    lesson_links = []
    for number, (doc, title) in enumerate(lessons, 1):
        item = link(f"tutorials/getting_started/{doc}", title)
        if item:
            item["number"] = number
            lesson_links.append(item)
    tutorial_groups = [
        group("Start here", [
            link("tutorials/getting_started/installation", "Installation"),
            link("tutorials/getting_started/trying_energia", "Try in your browser"),
        ], "tutorials/getting_started/index"),
        group("Build an energy system", lesson_links),
        group("Modeling guide", [
            link("tutorials/getting_started/initializing_models", "Model setup"),
            link("tutorials/defining_components/index", "Components"),
            link("tutorials/handling_attributes/index", "Attributes"),
            link("tutorials/mathematical_program/index", "Formulation and solving"),
            link("tutorials/plotting/index", "Plotting"),
            link("tutorials/additional_features/index", "Weather data"),
        ]),
        group("Help", [link("tutorials/troubleshooting/common_issues", "Common issues")],
              "tutorials/troubleshooting/index"),
    ]
    applications = "examples/case_studies/applications"
    studies = "examples/case_studies/studies_from_papers"
    model_groups = groups(applications) + [group("General modeling", [
        link("examples/modeling_examples", "Modeling examples"),
        link("examples/case_studies/index", "Examples overview", children=False),
    ])]
    publication_topics = []
    for section in env.get_doctree("publication_history").findall(nodes.section):
        if isinstance(section.parent, nodes.section) and not isinstance(section.parent.parent, nodes.section):
            item = link("publication_history", section[0].astext(), children=False)
            item["anchor"] = section["ids"][0]
            publication_topics.append(item)
    api_root = "_autosummary/energia"
    api_groups = [group("Modules", [
        link(api_root, "Module index", children=False),
        *(link(child, title) for title, child in entries(api_root)),
    ])]
    resources = [
        group("Start here", [
            link("tutorials/getting_started/installation", "Installation"),
            link("tutorials/getting_started/trying_energia", "Try in your browser"),
        ]),
        group("About Energia", [
            link("changelog", "What’s New?"),
            link("license", "Open Source, Always."),
        ]),
    ]
    section_groups = [tutorial_groups, model_groups, groups(studies),
                      [group("Research areas", publication_topics)], api_groups]
    env.energia_sections = []
    for (doc, title, _), sidebar in zip(_navigation, section_groups):
        members = descendants(doc)
        if doc == applications:
            members.update(descendants("examples/case_studies/index") - descendants(studies))
        if doc == "tutorials/index":
            members.add("tutorials/getting_started/index")
        env.energia_sections.append({"doc": doc, "title": title,
                                     "members": members, "groups": sidebar})
    env.energia_resources = resources


def homepage_plots(app):
    """Reuse each interactive export's actual SVG and inspection coordinates."""
    static = Path(app.srcdir) / "_static"
    output = Path(app.outdir) / "_static" / "plots" / "homepage"
    output.mkdir(parents=True, exist_ok=True)
    plots = {}
    for path in sorted((static / "plots" / "homepage").glob("*.html")):
        html = path.read_text(encoding="utf-8")
        image = html.split('src="data:image/svg+xml;base64,', 1)[1].split('"', 1)[0]
        payload = html.split('<script type="application/json">', 1)[1].split("</script>", 1)[0]
        (case,) = json.loads(payload)["cases"]
        (output / f"{path.stem}.svg").write_bytes(base64.b64decode(image, validate=True))
        panels = {}
        for row in case["rows"]:
            panels.setdefault(tuple(row["bounds"]), row)
        plot = {"panels": list(panels.values())}
        if path.stem != "hydrogen_regions":
            extra = static / "frontpage" / f"{path.stem}-data.json"
            plot["data"] = json.loads(extra.read_text(encoding="utf-8"))
        plots[path.stem] = plot
    return plots


def page_navigation(app, pagename, templatename, context, doctree):
    """Apply the shared header and the current section's navigation."""
    context["energia_navigation"] = _navigation
    # Use section names in the breadcrumb and reading order, even when a
    # landing page has a longer headline.
    section_labels = {context["pathto"](doc): label for doc, label, _ in _navigation}
    for item in (*context.get("parents", ()), context.get("prev"), context.get("next")):
        if item and item.get("link") in section_labels:
            item["title"] = section_labels[item["link"]]
    section = next((item for item in app.env.energia_sections
                    if pagename in item["members"]), None)
    if pagename.startswith("_modules/") or pagename in {"genindex", "py-modindex"}:
        section = app.env.energia_sections[-1]
    context["energia_section"] = section["doc"] if section else None
    context["energia_sidebar_title"] = section["title"] if section else "Resources"
    context["energia_sidebar_doc"] = section["doc"] if section else app.config.root_doc
    context["energia_sidebar_groups"] = section["groups"] if section else app.env.energia_resources
    context["energia_mobile_label"] = (
        "Lessons & guides" if section and section["doc"] == "tutorials/index"
        else f'{section["title"]} navigation' if section else "More resources"
    )
    if pagename == app.config.root_doc:
        context["plots"] = homepage_plots(app)
        app.add_css_file("frontpage/home.css")
        app.add_js_file("frontpage/plots.js", loading_method="defer")
        app.add_js_file("frontpage/home.js", loading_method="defer")
    elif pagename == "tutorials/index":
        app.add_css_file("tutorials/landing.css", priority=900)


def setup(app):
    app.connect("autodoc-skip-member", include_model_operator)
    app.connect("env-updated", build_navigation)
    app.connect("html-page-context", page_navigation)


# Import only local build configuration; package APIs come from the installation.
sys.path.insert(0, str(Path(__file__).resolve().parent / "_shared"))
from family_docs import configure

configure(globals(), Path(__file__).resolve().parent, incompatible=("vaelchi",))
globals()["html_static_path"].append("../tools/networks/assets/fonts")
globals()["html_css_files"].append("frontpage/header.css")
globals()["html_css_files"].append("landing.css")
html_js_files = [("navigation.js", {"defer": "defer"})]
html_sidebars = {"**": ["energia-sidebar.html", "energia-family.html"]}
html_theme_options.update({
    "article_header_start": ["energia-breadcrumbs.html"],
    "article_header_end": ["energia-page-tools.html", "energia-page-outline.html"],
    "secondary_sidebar_items": [],
})
