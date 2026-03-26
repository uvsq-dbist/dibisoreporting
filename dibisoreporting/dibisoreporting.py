from datetime import datetime
import logging
import os
from os.path import dirname, join, isdir, abspath
import re
import warnings
from pathlib import Path
import json


logging.captureWarnings(True)
# define a custom logging
log = logging.getLogger(__name__)
# log.addHandler(logging.StreamHandler())
# log_oa.addHandler(logging.FileHandler(__name__ + ".log"))
log.setLevel(logging.INFO)


class DibisoReporting:
    """
    Class to generate the BiSO report

    :cvar figures_dir_name: Directory where figures are stored.
    :cvar class_mapping: Dictionary that maps class names to actual classes
    :cvar default_plot_main_color: Default color for the main plot (blue)
    :cvar default_latexmkrc_file_content: Default content of the latexmkrc file.
    :cvar default_visualizations: Dictionary contains each type of plot to include in the report with the parameters of
        each plot.
    """

    figures_dir_name = "figures"

    # Map class names to actual classes
    class_mapping = {}

    default_plot_main_color = "blue"

    # an empty list means that the visualization won't be done, an empty dictionary in a list means that the
    # visualization will be done with the default values
    default_visualizations =  {}


    def __init__(
            self,
            entity_id: str = "",
            year: int | None = None,
            max_entities: int | None = 1000,
            max_plotted_entities: int = 25,
            plot_main_color: str | None = None,
            root_path: str | None = None,
            **kwargs,
    ):
        """
        Initialize the Biso class with the given parameters.

        :param entity_id: The ID of the entity to make the report on (e.g. the HAL collection identifier).
        :type entity_id: str
        :param year: The year of the report. If None, uses the current year.
        :type year: int | None, optional
        :param max_entities: Default maximum number of entities used to create the plot. Default 1000.
            Set to None to disable the limit. This value limits the number of queried entities when doing analysis.
            For example, when creating the collaboration map, it limits the number of works to query from HAL to extract
            the collaborating institutions from.
        :type max_entities: int | None, optional
        :param max_plotted_entities: Maximum number of bars in the plot or rows in the table. Default to 25.
        :type max_plotted_entities: int, optional
        :param plot_main_color: Main color used in the plots. Default to "blue". Plotly color.
        :type plot_main_color: str, optional
        :param root_path: Path to the root directory where the report and figures will be generated.
        :type root_path: str, optional
        """

        self.entity_id = entity_id
        if year is None:
            # get current year
            self.year = datetime.now().year
        else:
            self.year = year
        self.max_entities = max_entities
        self.max_plotted_entities = max_plotted_entities
        if plot_main_color is None:
            self.plot_main_color = self.default_plot_main_color
        else:
            self.plot_main_color = plot_main_color
        if root_path is None:
            raise AttributeError('root_path cannot be None')
        if isdir(dirname(abspath(root_path))):
           os.makedirs(root_path, exist_ok=True)
        else:
            raise ValueError(f"Unable to find path: {dirname(abspath(root_path))}")
        self.root_path = abspath(root_path)
        self.fig_dir_path = join(self.root_path, self.figures_dir_name)
        os.makedirs(self.fig_dir_path, exist_ok=True)

        self.macros_variables = {} # variables to include in the macros for the report generation
        self.macros = [] # macros to include for the report generation

        self.kwargs = kwargs

    def add_marco(self, name: str, value):
        """
        Add a LaTeX macro to the report.

        :param name: Name of the macro.
        :type name: str
        :param value: Value of the macro.
        :return:
        """
        self.macros.append("\\newcommand{\\" + name + "}{" + str(value) + "}")

    def generate_report(
            self,
            visualizations_to_make: dict[str, list[dict]] | None = None,
            import_default_visualizations = True
    ):
        """
        Generate the report by calling the specified functions with their parameters to create the desired
        visualizations. To select which visualization to make and configure them, you can use `visualizations_to_make`
        as follows:

        .. code-block:: python

            visualizations_to_make = {
                "AnrProjects": [
                    { "name": "anr1", "param1": "value1", "param2": "value2" },
                    { "name": "anr2", "param1": "value3", "param2": "value4" }
                ],
                "Chapters": [
                    { "name": "chapter1", "param1": "value1", "param2": "value2" }
                ],
                "CollaborationMap": [
                    { "name": "collab1", "max_entities": 1000, "resolution": 50, "map_zoom": True },
                    { "name": "collab2", "max_entities": 500, "resolution": 100, "map_zoom": False }
                ],
                "CollaborationNames": [
                    {}
                ],
                "Conferences": []
            }

        This example, will create:
          * 2 AnrProjects visualizations (with the parameters defined in the dictionaries)
          * 1 Chapters visualization
          * 2 CollaborationMaps visualizations
          * 1 Conferences CollaborationNames (with the default parameters as there is one empty dictionary)
          * 0 Conferences visualizations (as the list is empty)

        :param visualizations_to_make: A dictionary specifying which visualizations to make and their parameters.
        :type visualizations_to_make: list[dict[str, Any]]
        :param import_default_visualizations: Whether to import default visualizations settings. Defaults to True.
            To not generate a plot, set its dictionary in import_default_visualizations to an empty list.
            Example: If you don't want to generate the Conferences visualization, you can set
            import_default_visualizations as follows: ``import_default_visualizations = {"Conferences": []}``.
        :type import_default_visualizations: bool
        """
        if visualizations_to_make is None:
            visualizations_to_make = {}
        # merge default_visualizations and visualizations_to_make:
        if import_default_visualizations:
            for viz_type, configs in self.default_visualizations.items():
                # if the config is not defined in visualizations_to_make, we add it
                if viz_type not in visualizations_to_make.keys():
                    visualizations_to_make[viz_type] = configs
                else:
                    # for each config in default_visualizations
                    for config in configs:
                        # search if the config is provided in visualizations_to_make
                        for provided_config in visualizations_to_make[viz_type]:
                            if 'name' in config.keys():
                                if config['name'] == provided_config.get('name'):
                                    for config_key, config_val in config:
                                        # if keys are in default config and visualizations_to_make, we keep the value in
                                        # visualizations_to_make
                                        if config_key not in provided_config.keys():
                                            visualizations_to_make[viz_type][config_key] = config_val
                                    break
                            # we match configs when they both have empty name or no name
                            elif (('name' not in config.keys() or config['name'] == '') and
                                  ('name' not in provided_config.keys() or provided_config['name'] == '')):
                                for config_key, config_val in config.items():
                                    # if keys are in default config and visualizations_to_make, we keep the value in
                                    # visualizations_to_make
                                    if config_key not in provided_config.keys():
                                        visualizations_to_make[viz_type][config_key] = config_val
                                break
                        else:
                            # will be called if the previous loop did not end with a `break`, aka we didn't find a
                            # config match in visualizations_to_make and self.default_visualizations
                            visualizations_to_make[viz_type].append(config)

        # make visualizations:
        for viz_type, configs in visualizations_to_make.items():
            if not configs:
                continue
            if viz_type not in self.class_mapping.keys():
                warnings.warn(f"{viz_type} is not a valid visualization type for {self.__class__.__name__}")
                continue  # Skip unknown visualization types

            viz_class = self.class_mapping[viz_type]

            for config in configs:
                # Extract name and parameters
                name = config.get("name", "")
                stats_to_save = config.get("stats_to_save", {})
                params = {k: v for k, v in config.items() if k != "name" and k != "stats_to_save"}
                if "entity_id" not in params:
                    params["entity_id"] = self.entity_id
                if "year" not in params:
                    params["year"] = self.year
                if "max_entities" not in params:
                    params["max_entities"] = self.max_entities
                if "max_plotted_entities" not in params:
                    params["max_plotted_entities"] = self.max_plotted_entities
                if "main_color" not in params:
                    params["main_color"] = self.plot_main_color

                # Generate the figure
                # Instantiate the visualization class
                viz = viz_class(**params, **self.kwargs)
                # Fetch the data and get the stats
                stats = viz.fetch_data()
                print(f"fetching {viz_type} data")
                # Generate the figure
                fig = viz.get_figure()

                # Determine the file name
                if name:
                    file_name = re.sub( '(?<!^)(?=[A-Z])', '_', viz_class.__name__).lower() + "_" + name
                else:
                    file_name = re.sub( '(?<!^)(?=[A-Z])', '_', viz_class.__name__).lower()

                # Save the figure
                # the figure format is tex, bib or html : save the string directly in a file
                if viz_class.figure_file_extension in ["tex", "bib", "html"]:
                    file_name += "." + viz_class.figure_file_extension
                    output_file = join(self.fig_dir_path, file_name)
                    with open(output_file, "w", encoding='utf-8') as f:
                        f.write(fig)
                    # print(fig) 
                    print(f"{file_name} saved to {self.fig_dir_path} folder")
                # the figure format is png : save with plotly method
                else:
                    file_name += ".png"
                    output_file = join(self.fig_dir_path, file_name)
                    fig.write_image(output_file, scale=2)
                    # fig.show()
                    print(f"{file_name} saved to {self.fig_dir_path} folder") 

        # remplace le fichier de macros tex par un json généré à partir des arguments passés au lancement du script ou leurs valeurs par défaut
        metadata = {
                "reportyear": str(self.year),
                "halcollectionid": self.entity_id,
                "labacronym": self.entity_acronym or self.entity_id,
                "labfullname": self.entity_full_name,
                "datafetchdate": self.data_fetch_date,
                "max_entities": self.max_entities,
                "max_plotted_entities": self.max_plotted_entities,
        }

        dir_path = Path(self.root_path)
        metadata_file = dir_path / "names_and_macros.json"
        
        with open(metadata_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=4, ensure_ascii=False)
        
        print(f"Metadata JSON written to {metadata_file}")