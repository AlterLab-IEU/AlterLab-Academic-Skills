# Runtime dependencies

> **Generated** — do not edit by hand. Regenerate with `python3 scripts/gen_runtime_deps.py`; refresh the recorded versions with `--resolve`. CI fails if this file is stale (`--check`).

Skills install Python packages when they run (`uv run --with`, `pip install` in a code block, or a PEP 723 block in a bundled script). Nothing pins them, so a fresh install gets the newest release that matches the bound a skill writes, and most skills write none. This page lists every such package, the skills that install it, the bound as written, and the newest release on PyPI on the recorded date (what an install with no bound got that day). A recorded version is not a claim that a skill was evaluated with it: the behavioral runs did not record library versions. From the next release on, every GitHub release carries `runtime-dependencies.json`, resolved on release day. CI fails when a skill tells users to install a name PyPI does not have (a later registration of that name would run someone else's code); `custom index only` marks packages installed with `--find-links`.

**245 packages**, **184** with no version bound in any skill. Versions recorded: 2026-12-10 (newest release on pypi.org).

| Package | Bound as written | Recorded version | Installed by | Skills |
|---|---|---|---|---:|
| `accelerate` | none | `1.16.0` | uv --with | 1: `alterlab-transformers` |
| `aeon` | `>=1.6` | `1.6.0` | pip install, uv --with | 1: `alterlab-aeon` |
| `amazon-braket-pennylane-plugin` | none | `1.36.1.post0` | pip install | 1: `alterlab-pennylane` |
| `anndata` | none | `0.14.0` | pip install | 1: `alterlab-anndata` |
| `anthropic` | none | `2.19.0` | pip install | 1: `alterlab-neuropixels` |
| `arboreto` | none | `0.1.6` | pip install | 1: `alterlab-arboreto` |
| `arviz` | `>=1.1` | `1.3.0` | uv --with | 1: `alterlab-pymc` |
| `ase` | none | `3.30.0` | uv --with | 2: `alterlab-pymatgen`, `alterlab-rowan` |
| `astropy` | none | `8.0.3` | pip install, uv --with | 1: `alterlab-astropy` |
| `azure-quantum` | none | `3.14.0` | pip install | 1: `alterlab-cirq` |
| `benchling-sdk` | `>=1.25,<2` | `1.25.0` | pip install, uv --with | 1: `alterlab-benchling` |
| `bertopic` | `>=0.16` | `0.17.4` | uv --with | 1: `alterlab-text-as-data` |
| `bionty` | none | `2.6.0` | pip install | 1: `alterlab-lamindb` |
| `biopython` | none | `1.88` | uv --with | 5: `alterlab-alphafold-db`, `alterlab-benchling`, `alterlab-biopython`, `alterlab-eda` +1 |
| `bioservices` | none | `1.16.1` | pip install | 1: `alterlab-bioservices` |
| `bioversions` | none | `0.12.8` | pip install | 1: `alterlab-drugbank` |
| `boltz` | none | `2.2.1` | pip install | 1: `alterlab-boltz` |
| `bombcell` | none | `0.94` | pip install | 1: `alterlab-neuropixels` |
| `borzoi-pytorch` | none | `0.5.1` | pip install | 1: `alterlab-borzoi` |
| `cairosvg` | none | `2.9.1` | uv --with | 4: `alterlab-generate-image`, `alterlab-infographics`, `alterlab-scientific-schematics`, `alterlab-scientific-slides` |
| `cartopy` | none | `0.26.0` | pip install | 2: `alterlab-geomaster`, `alterlab-geopandas` |
| `cellxgene-census` | none | `1.18.0` | pip install | 1: `alterlab-cellxgene` |
| `chai-lab` | `==0.6.1` | `0.6.1` | pip install | 1: `alterlab-chai` |
| `chembl-webresource-client` | none | `0.10.9` | uv --with | 1: `alterlab-chembl` |
| `cirq` | none | `1.7.0` | pip install | 1: `alterlab-cirq` |
| `cirq-core` | none | `1.7.0` | pip install | 1: `alterlab-cirq` |
| `cobra` | none | `0.32.1` | pip install | 1: `alterlab-cobrapy` |
| `colabfold` | none | `1.6.3` | pip install | 1: `alterlab-alphafold` |
| `comet-ml` | none | `3.59.0` | pip install | 1: `alterlab-pytorch-lightning` |
| `contextily` | none | `1.7.1` | pip install | 2: `alterlab-geomaster`, `alterlab-geopandas` |
| `cvxopt` | none | `1.3.3` | uv --with | 1: `alterlab-neurokit2` |
| `dash` | none | `4.5.2` | uv --with | 1: `alterlab-plotly` |
| `dask` | `>=2025.1` | `2026.11.0` | uv --with | 1: `alterlab-dask` |
| `dask-geopandas` | none | `0.5.0` | pip install | 1: `alterlab-geomaster` |
| `datacommons-client` | none | `2.1.6` | pip install | 1: `alterlab-datacommons` |
| `datamol` | `>=0.13` | `0.13.0` | pip install, uv --with | 1: `alterlab-datamol` |
| `datasets` | none | `5.2.0` | uv --with | 1: `alterlab-transformers` |
| `deepchem` | none | `2.8.0` | pip install | 1: `alterlab-deepchem` |
| `deepspeed` | none | `0.20.2` | pip install | 1: `alterlab-pytorch-lightning` |
| `deeptools` | none | `4.1.0` | pip install | 1: `alterlab-deeptools` |
| `denario` | `>=1.0` | `1.0.1` | pip install, uv --with | 1: `alterlab-denario` |
| `dowhy` | `>=0.12` | `0.14` | uv --with | 1: `alterlab-causal-inference` |
| `drugbank-downloader` | none | `0.2.1` | pip install, uv --with | 1: `alterlab-drugbank` |
| `dxpy` | none | `0.422.0` | pip install, uv --with | 1: `alterlab-dnanexus` |
| `earthengine-api` | none | `1.7.56` | pip install | 1: `alterlab-geomaster` |
| `econml` | `>=0.15` | `0.17.1` | uv --with | 1: `alterlab-causal-inference` |
| `edgartools` | `>=5.58` | `6.6.0` | uv --with | 1: `alterlab-edgartools` |
| `ensembl-rest` | `==0.3.4` | `0.3.4` | pip install | 1: `alterlab-ensembl` |
| `esm` | `>=3.4,<3.5` | `3.5.1` | pip install | 1: `alterlab-esm` |
| `ete3` | `==3.1.3` | `3.1.3` | pip install | 2: `alterlab-etetoolkit`, `alterlab-phylogenetics` |
| `ete4` | none | `4.4.0` | pip install | 1: `alterlab-etetoolkit` |
| `factor-analyzer` | none | `0.5.1` | uv --with | 1: `alterlab-sem-psychometrics` |
| `fiona` | none | `1.10.1` | pip install | 1: `alterlab-geomaster` |
| `flash-attn` | `<1.0.5` | `2.8.3.post2` | pip install | 2: `alterlab-esm`, `alterlab-scgpt` |
| `flowio` | none | `1.4.0` | pip install | 1: `alterlab-flowio` |
| `fluidsim` | none | `26.10.0` | pip install, uv --with | 1: `alterlab-fluidsim` |
| `folium` | none | `1.0.0` | pip install, uv --with | 2: `alterlab-geomaster`, `alterlab-geopandas` |
| `fredapi` | none | `0.5.2` | uv --with | 1: `alterlab-fred` |
| `gcsfs` | none | `2026.12.0` | uv --with | 2: `alterlab-geomaster`, `alterlab-zarr` |
| `geniml` | none | `0.9.0` | pip install | 1: `alterlab-geniml` |
| `geoalchemy2` | none | `0.21.0` | pip install | 1: `alterlab-geopandas` |
| `geopandas` | none | `1.2.1` | pip install, uv --with | 2: `alterlab-geomaster`, `alterlab-geopandas` |
| `geoparse` | none | `2.0.4` | uv --with | 1: `alterlab-geo` |
| `gget` | none | `0.30.8` | pip install | 1: `alterlab-gget` |
| `girth` | none | `0.8.0` | uv --with | 1: `alterlab-sem-psychometrics` |
| `google-cloud-bigquery` | none | `3.47.1` | uv --with | 1: `alterlab-alphafold-db` |
| `gsutil` | none | `5.39` | pip install | 1: `alterlab-alphafold-db` |
| `gtars` | none | `0.12.0` | pip install | 1: `alterlab-gtars` |
| `gymnasium` | none | `1.4.0` | uv --with | 1: `alterlab-stable-baselines3` |
| `h5py` | none | `3.16.0` | uv --with | 1: `alterlab-eda` |
| `histolab` | `==0.7.0` | `0.7.0` | pip install | 1: `alterlab-histolab` |
| `hypogenic` | none | `0.3.5` | pip install | 1: `alterlab-hypogenic` |
| `ibl-neuropixel` | none | `1.15.1` | pip install | 1: `alterlab-neuropixels` |
| `ibllib` | none | `4.2.0` | pip install | 1: `alterlab-neuropixels` |
| `idc-index` | `==0.13.4`, `>=0.13.4` | `0.13.6` | pip install, uv --with | 1: `alterlab-imaging-data-commons` |
| `igraph` | none | `1.0.0` | pip install | 1: `alterlab-scanpy` |
| `jax` | none | `0.12.1` | pip install | 1: `alterlab-alphafold` |
| `kaleido` | none | `1.5.2` | uv --with | 1: `alterlab-plotly` |
| `keplergl` | none | `0.4.0` | pip install | 1: `alterlab-geomaster` |
| `kilosort` | none | `4.1.7` | pip install | 1: `alterlab-neuropixels` |
| `krippendorff` | `>=0.8` | `0.9.0` | uv --with | 1: `alterlab-qualitative-analysis` |
| `labapi` | none | `1.3.0` | pip install, uv --with | 1: `alterlab-labarchive` |
| `lamindb` | none | `2.13.0` | pip install | 1: `alterlab-lamindb` |
| `lamindb-core` | none | `2.13.0` | pip install | 1: `alterlab-lamindb` |
| `lamindb-wetlab` | none | `0.0.1` | pip install | 1: `alterlab-lamindb` |
| `laspy` | none | `2.7.0` | pip install | 1: `alterlab-geomaster` |
| `latch` | none | `2.79.0` | pip install, uv --with | 1: `alterlab-latchbio` |
| `lifelines` | none | `0.30.3` | uv --with | 1: `alterlab-clinical-decision` |
| `lightning` | `>=2.5` | `2.6.6` | uv --with | 1: `alterlab-pytorch-lightning` |
| `linearmodels` | `>=6` | `7.1` | uv --with | 1: `alterlab-causal-inference` |
| `litellm` | none | `1.113.1` | pip install, uv --with | 1: `alterlab-perplexity` |
| `lxml` | none | `6.2.1` | pip install, uv --with | 2: `alterlab-drugbank`, `alterlab-eda` |
| `mapclassify` | none | `2.11.0` | pip install, uv --with | 2: `alterlab-geomaster`, `alterlab-geopandas` |
| `markitdown` | none | `0.1.10` | pip install, uv --with | 2: `alterlab-markitdown`, `alterlab-pdf-extract` |
| `markitdown-mcp` | none | `0.0.1a9` | pip install | 1: `alterlab-markitdown` |
| `markitdown-ocr` | none | `0.1.3` | pip install | 1: `alterlab-markitdown` |
| `matchms` | `>=0.33` | `1.0.0` | pip install, uv --with | 1: `alterlab-matchms` |
| `matplotlib` | `<3.9` | `3.11.2` | pip install, uv --with | 14: `alterlab-alphafold-db`, `alterlab-brenda`, `alterlab-clinical-decision`, `alterlab-denario` +10 |
| `medchem` | none | `2.1.1` | pip install, uv --with | 1: `alterlab-medchem` |
| `mesa` | `>=3.4` | `3.5.4` | pip install, uv --with | 1: `alterlab-abm-mesa` |
| `miniwdl` | none | `1.16.0` | uv --with | 1: `alterlab-dnanexus` |
| `mlflow` | none | `3.18.1` | pip install | 1: `alterlab-pytorch-lightning` |
| `mne` | none | `1.13.2` | uv --with | 1: `alterlab-neurokit2` |
| `modal` | none | `1.7.0` | pip install | 1: `alterlab-modal` |
| `molfeat` | none | `1.0.0` | pip install | 1: `alterlab-molfeat` |
| `mountainsort5` | none | `0.5.10` | pip install | 1: `alterlab-neuropixels` |
| `mp-api` | none | `0.47.2` | pip install, uv --with | 1: `alterlab-pymatgen` |
| `nd2` | none | `0.12.1` | uv --with | 1: `alterlab-eda` |
| `neo` | none | `0.14.6` | pip install | 1: `alterlab-neuropixels` |
| `networkx` | `>=3.4` | `3.7` | pip install, uv --with | 4: `alterlab-geomaster`, `alterlab-networkx`, `alterlab-qualitative-methods`, `alterlab-sna` |
| `neuroconv` | none | `0.10.2` | pip install | 1: `alterlab-neuropixels` |
| `neurokit2` | `==0.2.13`, `>=0.2.13` | `0.3.0` | uv --with | 1: `alterlab-neurokit2` |
| `numba` | none | `0.68.1` | pip install | 1: `alterlab-scikit-bio` |
| `numpy` | none | `2.5.5` | pip install, uv --with | 5: `alterlab-alphafold-db`, `alterlab-imaging-data-commons`, `alterlab-pydicom`, `alterlab-scikit-learn` +1 |
| `odc-stac` | none | `0.5.3` | pip install | 1: `alterlab-geomaster` |
| `ogb` | none | `1.3.6` | uv --with | 1: `alterlab-torch-geometric` |
| `omero-py` | none | `5.23.0` | pip install | 1: `alterlab-omero` |
| `omop` | none | `0.2.1` | pip install | 1: `alterlab-lamindb` |
| `open3d` | none | `0.20.0` | pip install | 1: `alterlab-geomaster` |
| `openai` | none | `3.66.0` | pip install, uv --with | 4: `alterlab-markitdown`, `alterlab-parallel-web`, `alterlab-pdf-extract`, `alterlab-research-lookup` |
| `openmm` | none | `8.6.1` | pip install | 2: `alterlab-alphafold`, `alterlab-gget` |
| `openslide-bin` | none | `4.0.1.2` | pip install | 1: `alterlab-histolab` |
| `optimuskg` | none | `1.0.0` | pip install | 1: `alterlab-primekg` |
| `osmnx` | none | `2.2.0` | pip install | 1: `alterlab-geomaster` |
| `pandas` | `<3` | `3.1.2` | pip install, uv --with | 24: `alterlab-alpha-vantage`, `alterlab-alphafold-db`, `alterlab-brenda`, `alterlab-causal-inference` +20 |
| `parallel-web` | none | `1.8.0` | pip install, uv --with | 1: `alterlab-parallel-web` |
| `pathml` | none | `3.0.8` | pip install | 1: `alterlab-pathml` |
| `pdbfixer` | none | `1.12.0` | pip install | 1: `alterlab-molecular-dynamics` |
| `pdfplumber` | `>=0.11` | `0.11.11` | uv --with | 1: `alterlab-pdf-explore` |
| `pennylane` | none | `0.45.1` | pip install, uv --with | 1: `alterlab-pennylane` |
| `pennylane-cirq` | none | `0.44.0` | pip install | 1: `alterlab-pennylane` |
| `pennylane-ionq` | none | `0.45.0` | pip install | 1: `alterlab-pennylane` |
| `pennylane-qiskit` | none | `0.45.1` | pip install | 1: `alterlab-pennylane` |
| `phonopy` | none | `4.14.0` | uv --with | 1: `alterlab-pymatgen` |
| `pillow` | none | `13.0.0` | uv --with | 6: `alterlab-eda`, `alterlab-generate-image`, `alterlab-infographics`, `alterlab-pydicom` +2 |
| `pingouin` | `>=0.6` | `0.7.0` | uv --with | 1: `alterlab-statistical-analysis` |
| `piper-tts` | none | `1.9.0` | uv --with | 1: `alterlab-paper-2-web` |
| `planetary-computer` | none | `1.0.0` | pip install | 1: `alterlab-geomaster` |
| `plotly` | none | `7.2.0` | uv --with | 1: `alterlab-plotly` |
| `polars` | `>=1.0,<2` | `2.2.0` | uv --with | 2: `alterlab-polars`, `alterlab-survey-analysis` |
| `probeinterface` | none | `0.5.0` | pip install | 1: `alterlab-neuropixels` |
| `psims` | none | `1.4.0` | uv --with | 1: `alterlab-eda` |
| `psycopg` | none | `3.3.10` | pip install | 1: `alterlab-geopandas` |
| `pubchempy` | `>=1.0.5` | `1.0.5` | uv --with | 1: `alterlab-pubchem` |
| `pufferlib` | `==3.0.*` | `3.0.0` | uv --with | 1: `alterlab-pufferlib` |
| `pyarrow` | none | `26.0.1` | pip install | 1: `alterlab-geopandas` |
| `pydeseq2` | `>=0.5,<0.6` | `0.7.0` | pip install | 1: `alterlab-pydeseq2` |
| `pydicom` | `>=3.0` | `3.0.2` | uv --with | 2: `alterlab-imaging-data-commons`, `alterlab-pydicom` |
| `pyfixest` | `>=0.29` | `0.70.1` | uv --with | 1: `alterlab-causal-inference` |
| `pyg-lib` | none | custom index only | custom index, uv --with | 1: `alterlab-torch-geometric` |
| `pyhealth` | `>=2.0.2,<2.1` | `2.1.0` | uv --with | 1: `alterlab-pyhealth` |
| `pyjpegls` | none | `1.5.1` | uv --with | 1: `alterlab-pydicom` |
| `pylabrobot` | none | `0.2.2` | pip install | 1: `alterlab-pylabrobot` |
| `pylatexenc` | none | `2.11` | pip install | 1: `alterlab-qiskit` |
| `pylibjpeg` | none | `2.1.0` | uv --with | 1: `alterlab-pydicom` |
| `pylibjpeg-libjpeg` | none | `2.5.0` | uv --with | 1: `alterlab-pydicom` |
| `pylibjpeg-openjpeg` | none | `2.6.0` | uv --with | 1: `alterlab-pydicom` |
| `pylibjpeg-rle` | none | `2.2.0` | uv --with | 1: `alterlab-pydicom` |
| `pymatgen` | none | `2026.10.24` | pip install, uv --with | 1: `alterlab-pymatgen` |
| `pymc` | `>=6` | `6.4.0` | pip install, uv --with | 1: `alterlab-pymc` |
| `pymoo` | `>=0.6.1` | `0.6.2` | pip install, uv --with | 1: `alterlab-pymoo` |
| `pymupdf` | `>=1.24` | `2.2` | pip install, uv --with | 4: `alterlab-markitdown`, `alterlab-paper-2-web`, `alterlab-pdf-explore`, `alterlab-scientific-slides` |
| `pyopenms` | `>=3.4` | `3.6.0` | pip install | 1: `alterlab-pyopenms` |
| `pypdf` | none | `7.3.1` | uv --with | 1: `alterlab-scientific-slides` |
| `pyproj` | none | `3.8.0` | pip install | 1: `alterlab-geomaster` |
| `pyrecorder` | none | `0.2.1` | pip install | 1: `alterlab-pymoo` |
| `pysam` | none | `0.24.1` | pip install | 2: `alterlab-cosmic`, `alterlab-pysam` |
| `pyscf` | none | `2.15.1` | pip install | 1: `alterlab-qiskit` |
| `pystac-client` | none | `0.9.1` | pip install | 1: `alterlab-geomaster` |
| `pytdc` | none | `1.1.15` | pip install | 1: `alterlab-pytdc` |
| `pyteomics` | none | `5.0.2` | uv --with | 1: `alterlab-eda` |
| `python-dotenv` | none | `1.2.4` | pip install | 3: `alterlab-adaptyv`, `alterlab-perplexity`, `alterlab-scientific-schematics` |
| `python-gdcm` | none | `3.2.6` | uv --with | 1: `alterlab-pydicom` |
| `python-pptx` | none | `1.0.2` | pip install, uv --with | 2: `alterlab-pptx-posters`, `alterlab-scientific-slides` |
| `pyvo` | `>=1.9` | `1.10.0` | pip install | 1: `alterlab-astropy` |
| `pyyaml` | none | `6.0.4` | uv --with | 1: `alterlab-clinical-decision` |
| `pyzotero` | none | `1.18.0` | uv --with | 1: `alterlab-pyzotero` |
| `qiskit` | `>=2,<3` | `2.6.3` | pip install | 1: `alterlab-qiskit` |
| `qiskit-algorithms` | none | `0.4.0` | pip install | 1: `alterlab-qiskit` |
| `qiskit-ibm-runtime` | none | `0.52.1` | pip install | 1: `alterlab-qiskit` |
| `qiskit-machine-learning` | none | `0.9.1` | pip install | 1: `alterlab-qiskit` |
| `qiskit-nature` | none | `0.8.0` | pip install | 1: `alterlab-qiskit` |
| `qiskit-optimization` | none | `0.7.0` | pip install | 1: `alterlab-qiskit` |
| `qutip` | none | `5.3.1` | pip install | 1: `alterlab-qutip` |
| `qutip-qip` | none | `0.4.2` | pip install | 1: `alterlab-qutip` |
| `qutip-qtrl` | none | `0.2.0` | pip install | 1: `alterlab-qutip` |
| `rasterio` | none | `1.5.2` | custom index, pip install, uv --with | 1: `alterlab-geomaster` |
| `rc-foundry` | none | `1.0.0` | pip install | 1: `alterlab-rfdiffusion` |
| `rcsb-api` | `>=1.7` | `1.7.3` | uv --with | 1: `alterlab-pdb` |
| `rdkit` | none | `2026.9.3` | PEP 723, pip install, uv --with | 4: `alterlab-drugbank`, `alterlab-matchms`, `alterlab-rdkit`, `alterlab-rowan` |
| `rdrobust` | `>=1.3` | `2.1.2` | uv --with | 1: `alterlab-causal-inference` |
| `reactome2py` | none | `3.0.0` | uv --with | 1: `alterlab-reactome` |
| `requests` | `>=2.31` | `2.34.2` | PEP 723, pip install, uv --with | 19: `alterlab-adaptyv`, `alterlab-alpha-vantage`, `alterlab-alphafold-db`, `alterlab-arxiv` +15 |
| `rio-cogeo` | none | `7.0.4` | pip install | 1: `alterlab-geomaster` |
| `rioxarray` | none | `0.25.2` | pip install | 1: `alterlab-geomaster` |
| `rowan-python` | `>=3.2` | `3.3.4` | pip install | 1: `alterlab-rowan` |
| `s3fs` | none | `2026.9.0` | uv --with | 1: `alterlab-zarr` |
| `scanpy` | none | `1.13.0` | pip install, uv --with | 2: `alterlab-geniml`, `alterlab-scvi-tools` |
| `scgpt` | none | `0.2.4` | pip install | 1: `alterlab-scgpt` |
| `schemdraw` | none | `0.23` | uv --with | 1: `alterlab-scientific-schematics` |
| `scholarly` | none | `1.7.11` | pip install | 1: `alterlab-citation-mgmt` |
| `scikit-bio` | `>=0.7,<0.8` | `0.7.4` | pip install | 1: `alterlab-scikit-bio` |
| `scikit-learn` | `<1.8`, `>=1.8` | `1.10.0` | pip install, uv --with | 5: `alterlab-geo`, `alterlab-geomaster`, `alterlab-qualitative-methods`, `alterlab-scikit-learn` +1 |
| `scikit-survival` | `>=0.28` | `0.28.0` | uv --with | 1: `alterlab-scikit-survival` |
| `scipy` | none | `1.18.1` | uv --with | 2: `alterlab-alphafold-db`, `alterlab-geo` |
| `scvelo` | `==0.3.4` | `0.3.4` | pip install | 1: `alterlab-scvelo` |
| `scvi-tools` | none | `1.5.3` | pip install, uv --with | 1: `alterlab-scvi-tools` |
| `seaborn` | none | `0.13.2` | pip install, uv --with | 4: `alterlab-brenda`, `alterlab-geo`, `alterlab-scikit-learn`, `alterlab-seaborn` |
| `seekpath` | none | `2.2.2` | uv --with | 1: `alterlab-pymatgen` |
| `semopy` | `>=2.3` | `2.3.11` | uv --with | 1: `alterlab-sem-psychometrics` |
| `sentence-transformers` | `>=2.2` | `6.3.0` | uv --with | 1: `alterlab-text-as-data` |
| `shap` | `>=0.41` | `0.54.1` | uv --with | 1: `alterlab-shap` |
| `shapely` | none | `2.2.0` | pip install | 1: `alterlab-geomaster` |
| `simpy` | none | `4.1.2` | uv --with | 1: `alterlab-simpy` |
| `spikeinterface` | none | `0.106.0` | pip install | 1: `alterlab-neuropixels` |
| `sqlalchemy` | none | `2.1.10` | pip install | 1: `alterlab-geopandas` |
| `stable-baselines3` | `>=2.0` | `2.9.2` | uv --with | 1: `alterlab-stable-baselines3` |
| `statsmodels` | `>=0.14` | `0.15.0` | uv --with | 9: `alterlab-causal-inference`, `alterlab-denario`, `alterlab-geo`, `alterlab-meta-analysis` +5 |
| `stumpy` | none | `1.14.1` | uv --with | 1: `alterlab-aeon` |
| `svy` | `>=0.29` | `2026.0` | uv --with | 1: `alterlab-survey-analysis` |
| `sympy` | none | `1.14.0` | uv --with | 1: `alterlab-sympy` |
| `tblite` | none | `0.8.0` | uv --with | 1: `alterlab-rowan` |
| `tensorboard` | none | `2.22.0` | pip install | 1: `alterlab-pytorch-lightning` |
| `tiledb-cloud` | none | `0.14.4` | pip install | 1: `alterlab-tiledbvcf` |
| `tiledbsoma-ml` | none | `0.1.0` | pip install | 1: `alterlab-cellxgene` |
| `timesfm` | `>=2.0` | `3.0.2` | pip install, uv --with | 1: `alterlab-timesfm` |
| `torch` | none | `2.15.0` | custom index, pip install, uv --with | 3: `alterlab-torch-geometric`, `alterlab-torchdrug`, `alterlab-transformers` |
| `torch-cluster` | none | `1.6.3` | pip install | 1: `alterlab-torchdrug` |
| `torch-geometric` | none | `2.8.1` | custom index, pip install, uv --with | 2: `alterlab-geomaster`, `alterlab-torch-geometric` |
| `torch-scatter` | none | `2.1.2` | pip install, uv --with | 2: `alterlab-torch-geometric`, `alterlab-torchdrug` |
| `torch-sparse` | none | `0.6.18` | uv --with | 1: `alterlab-torch-geometric` |
| `torchdrug` | `==0.2.1` | `0.2.1` | pip install | 1: `alterlab-torchdrug` |
| `torchgeo` | none | `0.10.1` | pip install | 1: `alterlab-geomaster` |
| `transformers` | `>=5` | `5.27.0` | uv --with | 1: `alterlab-transformers` |
| `umap-learn` | `>=0.5,<0.6` | `0.6.0` | pip install, uv --with | 2: `alterlab-scikit-learn`, `alterlab-umap` |
| `unitmatchpy` | none | `3.7.0` | pip install | 1: `alterlab-neuropixels` |
| `uspto-opendata-python` | none | `0.8.3` | pip install | 1: `alterlab-uspto` |
| `vaex` | `==4.19.*` | `4.20.0` | pip install, uv --with | 1: `alterlab-vaex` |
| `wandb` | none | `0.31.3` | pip install | 1: `alterlab-pytorch-lightning` |
| `weasyprint` | none | `70.0` | uv --with | 1: `alterlab-paper-2-web` |
| `xarray` | none | `2026.12.0` | pip install, uv --with | 1: `alterlab-geomaster` |
| `xgboost` | none | `3.4.1` | pip install | 1: `alterlab-geomaster` |
| `yokatlas-py` | none | `0.7.0` | pip install, uv --with | 1: `alterlab-yokatlas` |
| `zarr` | `>=3` | `3.4.2` | uv --with | 2: `alterlab-geomaster`, `alterlab-zarr` |
| `zeep` | none | `4.3.3` | pip install | 1: `alterlab-brenda` |
