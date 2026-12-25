# -*- coding: utf-8 -*-
"""
What the site says, taken from Anna's seven project documents in Drive.

The pictures are listed in the order the documents put them, and each
caption sits with the picture it followed there. Where one caption covered
two pictures, the two are kept together under it rather than split, because
that is how the document reads.

A handful of plain typing slips are corrected here — "Dispensary" for
distributary, "cooperations" for corporations — and nothing else is touched.
Her wording stands as written.
"""

# a block is (kind, payload)
#   ("one",  stem, caption, note)         one picture, full width
#   ("duo",  [stem, stem], caption, note) two side by side, one caption
#   ("row",  [(stem, caption), ...])      two or three side by side, a caption each
#
# The first block of every project opens on the picture of its cover: it is the
# one that grows out of the index when the cover is tapped. Where that picture is
# a square or a portrait, too tall to fill a laptop on its own, it stands in a
# "row" with another, and comes first.
#   ("para", text)                        a paragraph of hers between plates

PROJECTS = [
 dict(
  slug="distributary", title="distributary",
  studio_line="413 Building Design with Landscape Studio",
  year="fall 2026", place="6001 Forest Lawn Dr, Los Angeles",
  professor="Jason Payne",
  cover="cover-distributary",
  text="Distributary reconfigures the Headworks site, between the LA River, the "
       "freeway and Griffith Park, as a stormwater retention basin: a concrete-lined "
       "depression set below existing grade and backfilled with earth graded to drain "
       "toward a network of distributary canals connected to the LA River at both ends. "
       "The canals sit below grade and fall gently from east to west, with planted banks, "
       "shallow shelves along their edges and a deeper centre channel. Unlike a dry "
       "detention basin, the system keeps a permanent pool, spread as a shallow layer "
       "across the canals rather than held in deep storage, while the two Headworks "
       "reservoirs remain buried beneath a public park on their roofs. The building, an "
       "offset of the canal edge with its floor above the storm level, houses the "
       "Headworks Operation Center to manage water levels and the Water Quality Lab to "
       "monitor water quality, and is raised to canopy height so visitors can watch the "
       "four target bird species feeding and nesting along the planted shallow-water "
       "edges from its ramps, viewing platforms and bird-watching tower.",
  blocks=[
    ("one", "distributary-01", "east view render", None),
    ("one", "distributary-02", "site plan",
     "2 existing reservoirs become passive parks, retaining basin containing all "
     "the site and new construction to the west."),
    ("one", "distributary-03", "longitudinal section oblique", None),
    ("one", "distributary-04", "west view, standing on top of reservoir", None),
    ("one", "distributary-05", "enlarged ground plan", None),
    ("one", "distributary-06", "enlarged below ground plan", None),
    ("duo", ["distributary-07", "distributary-08"], "interior views", None),
    ("one", "distributary-09", "chunk model", None),
  ]),

 dict(
  slug="house-in-common", title="house in common",
  studio_line="401 Tech Core Studio",
  year="spring 2026", place="1816 N Wilton Pl, Los Angeles",
  professor="Miroslava Brooks",
  cover="cover-house-in-common",
  text="This project reimagines housing as a collective framework rather than a "
       "collection of private units. By reducing enclosed personal space to the essential "
       "minimum and redistributing that area into shared kitchens, dining rooms, and open "
       "circulation, the project argues that the richest domestic life happens where "
       "people naturally come together: at the table, in passing through a shared "
       "corridor, in the unplanned encounters that occur when daily routines overlap. "
       "Dwellings are offered as a range of flexible types, calibrated to different "
       "inhabitants and ways of living, each one incomplete on its own and made whole by "
       "the communal spaces that surround it. This duality between private and collective "
       "is made legible in the building itself — the north facade is enclosed and "
       "introverted, while the south facade opens fully outward, each elevation a direct "
       "expression of the life it serves. In Los Angeles, where the climate dissolves the "
       "boundary between inside and outside for most of the year, the project extends "
       "daily life outward where activities unfold across semi-exterior and open-air "
       "environments.",
  blocks=[
    ("one", "house-in-common-01", "render", None),
    ("one", "house-in-common-02", None, None),
    ("one", "house-in-common-03", "ground level plan", None),
    ("one", "house-in-common-04", "second level plan", None),
    ("one", "house-in-common-05", "physical model", None),
    ("one", "house-in-common-06", "long section", None),
    # Her own thermal section, moving: the cool air comes in low, warms and
    # leaves at the top, inside the shapes and along the dashes she drew. A
    # click opens the drawing itself.
    ("film", "house-in-common-07", "thermal hierarchy",
     "This section shows how the building heats and cools itself without mechanical "
     "systems. Concrete and hemcrete floors absorb heat from the sun and from people "
     "during the day. At night they release it, as cool air comes in through low "
     "openings and pushes the warm air up and out through clerestory windows and "
     "ceiling vents. The result is a range of thermal zones, from semi-exterior to "
     "interior."),
  ]),

 dict(
  slug="tilt", title="tilt",
  studio_line="412 Building Design Studio",
  year="winter 2026", place="6246 Wilshire Boulevard, Los Angeles",
  professor="Yara Feghali",
  cover="cover-tilt",
  text="Drawing on Lina Bo Bardi’s MASP, where two monumental portal frames lift the "
       "museum and leave the ground beneath free as a public plaza, this arboretum is "
       "anchored by two L-shaped frames that collect the roof loads and resist lateral "
       "forces, carrying them down to grade. Because the frames do the lateral work, the "
       "rest of the structure can almost disappear: the three squares turn away from "
       "Wilshire Boulevard to face south and step down the slope on a field of slender "
       "columns. Along Wilshire, a large retaining wall holds back the ground and supports "
       "the structure while shielding visitors from the street’s noise, and toward the "
       "park the elevation opens into a screen of columns and lattice roofs that filter "
       "light like a canopy and blend in with the tree trunks. Hidden this way in the "
       "landscape, the structure leaves the ground beneath open, as at MASP, for the trees "
       "and the people moving through them.",
  blocks=[
    ("one", "tilt-01", "physical model made from basswood, cardboard, 3d print", None),
    # Anna's own animation: the three squares, how they turn and rise, the
    # two frames that hold them. The text above it says the same in words.
    ("film", "tilt-massing", "massing diagram", None),
    ("one", "tilt-02", "site plan", None),
    ("one", "tilt-03", "2nd and 3rd floor plan", None),
    ("one", "tilt-04", "ground and basement plan", None),
    ("one", "tilt-05", "north section a–a", None),
    ("row", [("tilt-06", "east section b–b"), ("tilt-07", "physical model")]),
    ("one", "tilt-08", "north and south perspective elevations",
     "All program is south facing, maximising sunlight exposure for the trees and "
     "protecting the park from noise and chemical pollution."),
  ]),

 dict(
  slug="topo-on-topo", title="topo on topo",
  studio_line="411 Introductory Design Studio",
  year="fall 2025", place="Topanga, Los Angeles",
  professor="Ben Freyinger",
  cover="cover-topo-on-topo",
  text="Topo on topo is an intertidal architecture that binds land, sea, and structure. "
       "This childcare and wellness space is located along the coastline, where the land "
       "and sea meet in a constantly shifting dialogue. The structure rests lightly on the "
       "site, following the natural topography. It’s composed of two interdependent planes "
       "that interact not only with each other but also with the surrounding landscape. At "
       "certain moments, these planes touch — either meeting the ground for structural "
       "clarity or reaching down to the sea floor to create visual and spatial anchors.",
  blocks=[
    # The model is what stands on the index, so it is what the page opens on;
    # the same photograph used to come again further down.
    ("one", "topo-on-topo-model", "physical model made from mdf, resin, 3d print", None),
    # Twelve silent seconds built from the two plans themselves: they lie
    # flat, the view tilts, and the roof plane lifts off the ground plane.
    # The project is two interdependent planes, so the motion says what the
    # text says. Made by assets/motion/stage.html, recorded frame by frame.
    ("film", "topo-on-topo", "the two planes", None),
    ("row", [("topo-on-topo-01", "roof plan"), ("topo-on-topo-02", "ground plan")]),
    ("para",
     "The openings carved into the upper plane allow rainwater to filter through. As it "
     "falls, the water is guided into the base plate, where it’s collected and stored. The "
     "depressions along the lower plane are made from a porous material that allows "
     "saltwater to seep in, encouraging marine organisms and vegetation to inhabit the "
     "structure. Over time, these areas begin to form reef-like ecosystems. After heavy "
     "rainfall, the tide pools fill with brackish water, creating ever-changing "
     "microhabitats. The landscape is designed to choreograph circulation through shifting "
     "elevations and gentle contours, resulting in a whimsical, exploratory experience. "
     "The program grows from this base structure in the form of lightweight pavilions, "
     "which can be added or adapted as needed."),
    # Anna's own: the openings and the depressions of the paragraph above,
    # as they are made
    ("film", "topo-on-topo-massing", "massing diagram", None),
    ("row", [("topo-on-topo-03", "program density diagram"),
             ("topo-on-topo-04", "topography diagram")]),
    ("one", "topo-on-topo-06", "section a–a", None),
    ("one", "topo-on-topo-07", "section b–b", None),
  ]),

 dict(
  slug="nha", title="nhà",
  studio_line="BFA Interior Design Thesis",
  year="spring 2025", place="Mekong Delta, Vietnam",
  professor="Gokhan Kodalak",
  cover="cover-nha",
  text="With my project, I seek to conceptualize a floating, self-sustaining community "
       "where water is desalinated, electricity is produced and agriculture is made "
       "sustainable, for fishermen, farmers, and families living the Mekong Delta that "
       "will lose their homes due to the rising sea levels. I seek to provide a "
       "contemporary but culturally-rooted solution by navigating the tension between the "
       "indigenous ways of Vietnamese architecture and progressive, adapted solutions. My "
       "design consists of a floating village, an ecosystem and network of modular "
       "platforms which contain homes, shrimp farms, agricultural land, community spaces "
       "and market places. The floating village will aim to mimic the natural cycles of "
       "ecosystems in order to be self-sufficient and regenerative. Located in the Mekong "
       "Delta in Vietnam, this historical community has always been located on the "
       "riverbank and has lived in symbiosis with the water patterns, from flooding to "
       "dryer seasons. The floating village will further accentuate the historical "
       "relationship between the community and the water and allow for a secure future "
       "amidst the climate catastrophes.",
  blocks=[
    ("row", [("nha-05", "photoshop render collage"),
             ("nha-04", "modular platform assembly")]),
    # Anna's own: from the five modules to a platform, from that to the village
    ("film", "nha-massing", "massing diagram", None),
    ("one", "nha-01", "spatial agency",
     "Studying the existing floating market behaviour."),
    ("one", "nha-02", "social community",
     "Fishermen of the Mekong Delta, slowly being replaced by large corporations and "
     "being left with only pollution."),
    ("one", "nha-03", "abiotic factor",
     "Rising sea levels: by 2150 the Mekong Delta will be fully submerged."),
    ("one", "nha-06", "site plan", None),
    ("one", "nha-07", "section a–a",
     "The floating village is composed of interconnected systems that together form a "
     "self-sufficient community."),
    ("one", "nha-08", "floor plans", None),
    ("one", "nha-09", "perspective views", None),
  ]),

 dict(
  slug="harvest-hub", title="harvest hub",
  studio_line="Interior Design Studio 5",
  year="fall 2025", place="636 6th Avenue, New York",
  professor="Sohith Perera",
  cover="cover-harvest-hub",
  text="Harvest Hub reimagines the office of the future. It gives small, local business "
       "owners a place to promote their eco-responsible ventures and push for transparency "
       "in how food is produced. It invites the public to reconnect with where their food "
       "comes from, and it brings together people from across the food industry to work "
       "side by side. Through this multidisciplinary program, the office becomes more than "
       "a place to work: it acts as a hub for local sustainability, community engagement "
       "and urban renewal.",
  blocks=[
    ("row", [("harvest-hub-07", "physical model made from basswood and 3d print"),
             ("harvest-hub-04", "physical model")]),
    ("duo", ["harvest-hub-01", "harvest-hub-02"], "concept sketches", None),
    ("row", [("harvest-hub-03", "concept sketch"),
             ("harvest-hub-06", "exploded axo")]),
    ("one", "harvest-hub-05", "long perspective section", None),
    ("one", "harvest-hub-08", "interior views", None),
  ]),

 dict(
  slug="bloom-on-spring", title="bloom on spring",
  studio_line="Interior Design Studio 4",
  year="spring 2025", place="336 Spring St, New York",
  professor="Eugene Seoungho Park & Oluwalani Motunrayo",
  cover="cover-bloom-on-spring",
  text="Bloom on Spring is a mental and physical wellness space for the modern New Yorker, "
       "a biophilic oasis in the city. Bloom on Spring promotes the importance of slowing "
       "down and reconnecting with oneself whilst also promoting physical movement. The "
       "project consists of redesigning and transforming the Salt Shed, located by the "
       "Hudson River in West SoHo, into a community center. Strongly inspired by mushroom "
       "forms, this version of the Salt Shed represents the interaction between nature and "
       "the built environment, each influencing and enhancing the other to create a space "
       "that is not only functional but also environmentally sensitive. Individuals will "
       "feel as though they are escaping the cityscape and immersing themselves in a "
       "serene retreat. When designing Bloom On Spring, all of nature’s elements were "
       "taken into consideration, from the sun’s orientation to the proximity to the "
       "Hudson River. Its open, roofless structure calls to question ideas of social "
       "justice, inclusivity, and the concept of public and private space.",
  # her document of 22 December, in its order and with its captions; the
  # sensory garden comes first because it is the picture of the cover
  blocks=[
    ("one", "bloom-render-garden", "sensory garden", None),
    ("one", "bloom-on-spring-01", "design development", None),
    ("one", "bloom-model-hands", "physical model", None),
    ("one", "bloom-plan-1", "ground floor plan", None),
    ("one", "bloom-plan-2", "second floor plan", None),
    ("one", "bloom-plan-3", "third floor plan", None),
    ("one", "bloom-model-plan", "interior physical model", None),
    ("one", "bloom-section-long", "long perspective section", None),
    ("one", "bloom-section-short", "short perspective section", None),
    ("one", "bloom-model-roof", "physical model made from 3d print, basswood, cardstock", None),
  ]),
]

# The explorations tab: the same index and the same pages as the works, with
# what her documents say of each instead of a studio and a professor. The
# first picture is always the one of the cover, as everywhere else.
EXPLORATIONS = [
 dict(
  slug="bamboo-u", title="bamboo u",
  kind_line="Bamboo Building Workshop",
  facts=[("year", "summer 2025"), ("place", "Bali, Indonesia"),
         ("type", "bamboo building workshop, Bamboo U")],
  cover="cover-bamboo-u",
  text="I came to Bamboo U after completing my thesis on bamboo architecture. I had "
       "researched the material and designed it, and I wanted to learn how it is actually "
       "built. The course combined classes taught by engineers with work on site. "
       "Together, we built a back-of-house structure, taking it from individual poles to a "
       "standing frame. Every pole has its own diameter, taper and curve, so a drawing can "
       "only describe part of what gets built. The rest is worked out by hand, and by the "
       "group. I also designed and made a bamboo coffee table. At that scale, structure, "
       "joint and surface are all visible at once, and nothing can be left for a later "
       "detail to resolve. The two pieces connect my training in interior design to my "
       "work in architecture. My projects look for ways a building can collaborate with "
       "nature, through climate, ecology and site. Bamboo brought that idea down to the "
       "material itself, a plant whose growth shapes what can be made from it.",
  blocks=[
    ("row", [("bamboo-u-06", "bamboo coffee table"),
             ("bamboo-u-01", "bamboo u, summer 2025")]),
    ("row", [("bamboo-u-02", "coffee table legs made from laminated bamboo"),
             ("bamboo-u-04", "coffee table surface made from woven bamboo skin")]),
    ("row", [("bamboo-u-03", "process"),
             ("bamboo-u-05", "back of house structure"),
             ("bamboo-u-07", "detail")]),
  ]),

 dict(
  slug="bench", title="bench",
  kind_line="Personal Project",
  facts=[("year", "winter 2026"), ("place", "Los Angeles"),
         ("type", "personal project")],
  cover="cover-bench",
  text="Phenolic Plywood Bench. Designed and built using only handheld power tools. Flat "
       "panels interlock through simple notches, and the exposed edges reveal the layers "
       "of the plywood.",
  blocks=[
    ("row", [("bench-01", "bench"), ("bench-02", "detail"), ("bench-03", "back")]),
  ]),

 dict(
  slug="plaster-moss", title="plaster &amp; moss",
  kind_line="Material Exploration",
  facts=[("year", "winter 2025"), ("place", "Los Angeles"),
         ("type", "material exploration")],
  cover="cover-plaster-moss",
  text="Plaster and Moss Study. An exploration of how vegetation could integrate within "
       "concrete, tested in plaster. Cavities and eroded edges interrupt each solid block, "
       "giving moss a place to settle and blurring the line between the built and the "
       "natural.",
  blocks=[
    ("one", "plaster-moss-01", None, None),
    ("one", "plaster-moss-02", None, None),
  ]),
]

# The field on the welcome page: the folder Anna named "welcome page pics".
WELCOME = [
  ("w-drawing-2",   "site plan"),
  ("w-drawing-3",   "roof detail"),
  ("w-drawing-4",   "second floor sketch"),
  ("w-drawing-5",   "massing studies"),
  ("w-drawing-6",   "render"),
  ("w-drawing-7",   "render"),
  ("w-drawing-8",   "boats on the delta"),
  ("w-ricefields",  "rice fields"),
  ("w-simple-plan", "plan"),
  ("w-model-1",     "physical model"),
  ("w-model-2",     "physical model"),
  ("w-model-3",     "physical model"),
  ("w-model-4",     "physical model"),
  ("w-model-5",     "physical model"),
  ("w-model-6",     "wall section model"),
  ("w-drawing-1",   "module plans"),
]
