Hi everyone,

Today I am going to give you a short introduction to `QDynaFlow`, a free and open-source QGIS plugin to build pedestrian and car assignment models. It is both a static and dynamic simulation tool, and a very light substitute for recognised commercial tools such as PTV Visum, Aimsun, or even Legion or Pathfinder for pedestrian simulation. It is not meant to replace those established tools. Instead, it offers a free and simple alternative for people who want to build simple models and share both assumptions and results with stakeholders who might not own or be able to use heavy simulation tools.

The first step is to load a background on your QGIS canvas. Here I chose the CartoDB tiles, based on OpenStreetMap. You can load a CAD file if you are modelling a train station, a stadium, or any kind of building.

After installing the `QDynaFlow` plugin through the QGIS plugin manager, open it by pressing its icon.

Next, create a new project. You need to define your project coordinate system. This will be familiar to GIS analysts. If you are not familiar with it, search online for the official CRS of the location where you will be doing your modelling. In my case, I am going to build an example of an evacuation of the Jardin du Luxembourg in the centre of Paris. The official French CRS is Lambert 93 (EPSG:2154).

I give my project a name and select an empty folder to create the project files in.

Then add a scenario. There are two choices: cars or pedestrians. The abstract scenarios are for research purposes. Most of the concepts are the same for cars and pedestrians, with differences in the network layer fields. We will focus here on pedestrians.

Give the scenario a name. You can then choose the input layers: the network and the OD nodes. You can import them from external files or create them from scratch. Let's do it.

Once the scenario is created, the layers are created in the project folder, and a `QDynaFlow` group appears in the QGIS Layers panel. You can edit the network and OD nodes with the QGIS editing tools, or through the plugin for more control. We will first add links to the network.

Choose the type of link (flat ground, connector to an OD node, etc.). You can set their default properties. Let's choose a width of 4 m.

Links must only connect to each other at their start and end vertices. Snapping is enabled by default to snap links to each other.

We will now model the exits. They are narrower, so we will set their width to 2 m. Again, you can do this from the plugin or directly in the layer's attribute table.

Let's now model the demand.

First, we add the OD nodes. They must be connected to connector-type links. You can choose how many there are and have them incremented automatically.

Let's now create the OD matrix. You can create a square matrix, add the rows or columns one by one, or import a file from Excel, Parquet, etc. Let's adjust the matrix totals.

We will now create a few departure profiles to be assigned to different OD pairs.

Let's review our emissions and attractions before running the simulation.

Let's run the simulation now. We can choose between shortest-path and multipath assignment (other algorithms are planned). Pressing Run dynamic also always runs the static assignment first.

Let's look at the results. The static results include the assignment, the assignment per direction, the routes, and the clearance time.

Let's look at the animated results:

a video showing the location of the pinch points and how long they last
aggregated results that summarise the simulation

Thank you, and please try it yourself!