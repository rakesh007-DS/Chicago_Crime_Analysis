# Spatial clustering and frequent patterns

Review notebook: [02_spatial_and_patterns.ipynb](../notebooks/02_spatial_and_patterns.ipynb).

## Run
From the repository root, install the dependencies in requirements.txt, select the Python environment in Jupyter and run all cells of notebooks/02_spatial_and_patterns.ipynb. The shared data/chicago_crimes.csv is already tracked in the repository. The notebook was executed on Python 3.12 with scikit-learn 1.9.1, pandas 3.1.2, mlxtend 0.25.0, pyproj 3.8.0 and Folium 1.0.0. No new dataset is needed.

## Integration
Copy the notebook's function definitions into the team notebook, then call run_spatial_and_patterns(crimes) from the final main block. It returns the tables and summary dictionary used to produce the exports in results/spatial_patterns/. The final dashboard can load the CSV and JSON files directly without rerunning clustering or Apriori. Do not copy the standalone if __name__ block into the integrated notebook.

## Exports
- summary.json: headline metrics and all seven spatial diagnostic tables under the spatial_tables key (K-Means selection and cluster summaries; OPTICS selection, Xi sweep, sensitivity and cluster summaries; matched-sample comparison).
- kmeans_grid.csv and optics_grid.csv: 400 m aggregated geographic cells, cluster IDs and counts. K-Means covers the full dataset; OPTICS covers the sample only.
- kmeans_map.html and optics_map.html: interactive, layer-selectable maps (internet required for basemap and Leaflet assets).
- frequent_itemsets.csv and association_rules.csv: discovery results and later-period rule metrics.

For a diagnostic table, use pd.DataFrame(summary["spatial_tables"]["optics_summary"]) after loading summary.json.

OPTICS coverage is 71.6%, but its negative silhouette and different cluster counts on repeat sampling mean the map is exploratory. The Apriori check is chronological, not causal or predictive. See notebook for metric definitions and parameter-selection details.
