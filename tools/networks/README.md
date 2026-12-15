# Operating networks

Each drawing shows the connections available in one example. A dot marks
a junction on a shared resource balance. Following a branch tells you which
resource a process uses or supplies. It does not assign a particular generator
to a particular load. The arrows carry no information about flow magnitude.

| Example | Physical question | Scene |
| --- | --- | --- |
| [Scheduling](../../docs/examples/scheduling.ipynb) | How does wind generation meet a minimum delivery each quarter? | [Wind farm](scenes/scheduling.json) |
| [Design and scheduling](../../docs/examples/design_scheduling.ipynb) | How do generation and storage choices affect the quarterly schedule? | [Wind, solar and storage](scenes/design_scheduling.json) |
| [Houston](../../docs/examples/case_studies/houston_design.ipynb) | Why can electricity generation exceed the external load when we also deliver compressed hydrogen? | [Coupled carriers](scenes/houston_design.json) |

The first two examples share the wind conversion and the electricity outlet.
The second also sizes capacity, changes the demand profile and adds solar and a
battery. Houston uses the same positions for corresponding roles, with a
different time grid, resource declarations and delivery constraints. Each scene
defines its own model boundary.

## Materials and mobility

The [nexus notebook](../../docs/examples/case_studies/materials_mobility_nexus.ipynb)
uses two networks. The [materials scene](scenes/nexus_materials.json) ends
with electric vehicle delivery. The [mobility scene](scenes/nexus_mobility.json)
includes battery and gasoline production, vehicle assembly and two driving
activities that supply miles. Both use the same stationary storage geometry.

Open the full operating network at 1440 pixels wide to see the whole system.
Use the four 720-pixel panels in `details` for a notebook column. Each selects
a fixed rectangle of the master with its own caption and alt text. The panel
letters identify the same areas in the overview. Repeated E and V labels
refer to one electricity balance and one vent carbon dioxide balance within
each network. Braces mark construction materials for individual operations.

## Rebuild the figures

From the repository root, use Python with Matplotlib installed. The rendering
step is independent of Energia and the solver. The checked-in SVGs use
Matplotlib 3.11.2. The [Latin Modern fonts and license](assets/fonts/) travel
with the source.

```sh
python tools/networks/render.py docs/_static/networks
python tools/networks/render.py build/networks --formats svg pdf png
python tools/networks/render.py build/networks --compare
python tools/networks/render.py build/networks --scenes tools/networks/scenes/nexus_materials.json
```

The first command writes color and monochrome SVGs. The second also writes
vector PDFs and double-resolution PNGs. The third uses each scene’s
comparison frame. The three energy examples above share a 720 by 366 pixel
viewport. The last command renders just the listed scene, including its
detail panels. Pass additional paths after `--scenes` to render a selection.
The ordinary scheduling view crops the
empty rows, shortens the site boundary and places the key on one line. The
coordinates of the wind farm and its connections remain fixed.

## Trace a connection

Read the scene’s `source` for its notebook and model declarations. In
`edges`, each entry traces one directed path from one port to another. In the
three energy examples, each pair in `links` gives an Energia aspect and a
notebook cell ID. A path may
combine adjacent terms of a single balance. For instance, the Houston
`hydrogen` path links production at the electrolyzer to expenditure at the
compressor. The compressor also uses the `compression` branch of the
electricity balance.

In the nexus scenes, follow the group in each production or expenditure
link to its operating modes in `operations`. The corresponding entries in
[the coefficient file](../../docs/examples/case_studies/data/nexus.json)
are under `variants → variant → processes → group → conversion → mode`.
Consumption and release links name the external resource. The `increase`
and `decrease` links record the explicit inventory transitions in `build`.
That inventory appears in `states` because the notebook creates it directly.

The `operations` and `resources` entries map roles to model objects and
identify each resource's balance period. In the energy examples, storage expands into a charge
process, stored resource with inventory, and discharge process. The
[storage declaration](../../src/energia/components/operations/storage.py)
creates these constituents. The arrows in the lower strip show how they
connect. Time transitions belong to the inventory balance.

The scene's `view` selects the operating network and its visible annotations.
`joined` continues a single route across an intermediate port without
drawing an extra arrowhead. Use the scene's `caption` and `alt` when embedding
the SVG, and allow readers to open it at full size on narrow screens.

## Edit a scene

The scene’s `layout` names either [the energy layout](energy.json) or one
of the [family layouts](layouts/). A family can retain selected energy
anchors through `carrier_anchors`. Each layout records boxes, label positions, connection
ports, intermediate bends, shared rails, site boundaries and key positions
in CSS pixels. An edge without a bend runs directly between its ports.
Change a shared role here to keep it aligned in every scene. Select only
the roles and connections present in the example.

[The visual key](assets/encodings.json) separates process patterns from
resource lines. Wind, sunlight and gas are named external inputs. The
Houston notebook gives no gas composition. Both hydrogen streams share the
hydrogen line style and have distinct labels and resource identities.
Electrolysis and compression use the carrier production pattern. The
patterns and geometry stay fixed in the monochrome edition.
