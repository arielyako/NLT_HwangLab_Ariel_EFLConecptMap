# EFL Concept Map Study
This repository is made by Ariel for Master Degree's research about utilizing concept map to assist EFL study. The system in this repository is designed as the instrument of that research.

## Installation and Deployment
### environment
- FLASK_SECURIY_KEY
- LIGMAP_STORAGE_ROOT
- LIGMAP_HOST_IP (optional, default: localhost)
- LIGMAP_DB_HOST
- LIGMAP_DB_USER
- LIGMAP_DB_PASS
- LIGMAP_DB_NAME
- LIGMAP_LLM_MODEL_OPENAI
- LIGMAP_LLM_MODEL_NVIDIA
- LIGMAP_LLM_BASE_URL_OPENAI
- LIGMAP_LLM_BASE_URL_NVIDIA
- LIGMAP_LLM_OPENAI_API_KEY
- LIGMAP_LLM_NVIDIA_API_KEY

- LIGMAP_STORAGE_PHOTO (optional, default: cmPhotos)
- LIGMAP_STORAGE_LOG (optional, default: logFiles)
### configuration file
2. modify the configuration file
### models
#### list of used models
1. [BLIP Image Captioning Large](https://huggingface.co/Salesforce/blip-image-captioning-large)

#### models
1. make a new directory named 'Model'
2. Inside Model directory, create folders corresponds to the model name
3. download the models
3. put the models, processors, etc. inside the folder

## Contributing
Pull request are welcome. Please discuss in Issue if you have some suggestion.

## License
not licensed yet