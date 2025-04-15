# LigMap: EFL Writing Instruction using AI-Based Concept Map and Question Answer Response (QAR)
This repository is made by [ArielP](https://github.com/arielyako) for **Master Degree's research, titled Investigation of AI-Based Concept Map with Question Answer Response (QAR) to Facilitate Critical Level EFL Writing**, at Graduate Institute of [Network Learning Technology](https://www.lst.ncu.edu.tw/NLT_new/index_eng.php),[National Central University](https://www.ncu.edu.tw/tw/).

## Deployment
### Dependencies
This system is dependent to MySQL for the database. Internet connection is required to access contents from CDN.

### Setting Up Environment
It is advised to create <code>.env</code> file for easier installation
#### Required
----------------------
| Variables | description |
|-----|-------------|
| FLASK_SECURITY_KEY | Flask main API key, for API usage. |
| LIGMAP_DB_USER | Username of MYSQL Database. |
| LIGMAP_DB_PASS | Password of MYSQL Database. |
| LIGMAP_LLM_OPENAI_API_KEY | LLM call API, such as OpenAI's API. Some functions such as concept map and QAR will not work without this. |
----------------------------------

#### Optional
-------------------------------------
| Variables | Default | description |
|-----------|---------|-------------|
| LIGMAP_HOST_IP | 0.0.0.0 | where the system will be hosted, defaulted to open all IP. |
| LIGMAP_DB_HOST | 127.0.0.1 | Database host IP, defaulted to localhost. Change this if the database is served in another machine or IP. |
| LIGMAP_DB_NAME | ligmapdb | Database name. |
| LIGMAP_STORAGE_ROOT | OS's home directory* | Root folder of files generated within LigMap. **Note**: Setup volume properly if using Docker. |
| LIGMAP_STORAGE_PHOTO | cmPhotos | Folder storing photos uploaded. |
| LIGMAP_STORAGE_LOG | logFiles | Folder storing log files. |
| LIGMAP_LLM_NVIDIA_API_KEY |   -  |  Hard backup service, can only be changed in development build. |
| LIGMAP_LLM_MODEL_OPENAI | gpt-4o | LLM Model used. |
| LIGMAP_LLM_BASE_URL_OPENAI | https://api.openai.com/v1 | Base URL for the API service. |
| LIGMAP_LLM_MODEL_NVIDIA | meta/llama-3.1-405b-instruct | LLM Model used for hard backup service. |
| LIGMAP_LLM_BASE_URL_NVIDIA | https://integrate.api.nvidia.com/v1 | Base URL for the hard backup API service. |
| LIGMAP_TEACHER_SECRET_KEY1 | teacher | Secret token to access teacher system on /teacher/login?.... |
| LIGMAP_TEACHER_SECRET_KEY2 | teacherToken | Args looked by the system to get the teacher's secret token. Set this up for more security. |
----------------------

*home directory is different for each OS, detailed here:
- Windows: */AppData/Roaming/LigMap*
- Linux: */.config/LigMap*
- iOS: */Library/Application Support/LigMap*

### Deploying via Docker
Insall [docker engine](https://docs.docker.com/engine/install/).

#### Building and Saving Image
Skip this if the image is already built.
1. Open CMD/terminal
1. Move to the repository directory <code>cd *repository_directory*</code>
1. Run Docker desktop
1. Run the following command: <code>docker build -t *your_username*/ligmap .</code>
1. Open Docker desktop and check if Docker image is successfully built.
1. Run the following command to save the image, enabling image transfer to other machines: <code>docker save -o *save_directory/ligmap.tar* *your_username*/ligmap</code>
#### Loading Image
Make sure <code>ligmap.tar</code> is already available.
1. Open CMD/terminal
1. Run the following command: <code>docker load -i *load_directory/ligmap.tar*</code>
#### Running Docker Container
Make sure ligmap image is available in the Docker.
1. create <code>.env</code> file with all required variables, add optional variables if needed.
1. Run the image with following command: <code>docker run --env-file *directory_of_env_file_just_created/.env* --network *network_name* -p 5000:5000 *your_username*/ligmap</code>. Adjust the parameters if needed.
1. System will automatically build the database structure. **Make sure the database is only used for this system.** Do not manually build the database before running the system for the first time.
#### Running Docker Compose
Running with Docker Compose is easier, especially if only one machine is used.
1. create <code>.yml</code> file.
1. List the required service containers:
    - [mysql:8.0](https://hub.docker.com/_/mysql)
    - [phpmyadmin/phpmyadmin:latest](https://hub.docker.com/r/phpmyadmin/phpmyadmin)
    - *your_username*/ligmap
1. Setup the service enviroment in the <code>.yml</code> file or load the <code>.env</code> files.
1. Run <code>docker compose</code> with the <code>.yml</code> file.

More information, visit [Docker Official Documentation](https://docs.docker.com/)

### Deploying Development Build
Please refer to the Running Development Build in Scaling Up the System section.

## Scaling Up the System
### Setting Up Development Environment
1. Install [python 3.11.2](https://www.python.org/downloads/release/python-3112/)
1. Install virtual environment <code>pip insall venv</code>.
1. Clone repository <code>git clone https://github.com/arielyako/NLT_HwangLab_Ariel_EFLConecptMap</code>.
1. Mode to cloned repository folder <code>cd "directory"</code>
1. create <code>.env</code> file with all required variables, add optional variables if needed.
1. Create virtual environment <code>python -m venv .venv</code>.
1. Activate virtual environment <code>.venv/Scripts/activate</code>.
1. Install required packages <code>pip install -r requirements.txt</code>.
1. Install Phpmyadmin using [XAMPP](https://www.apachefriends.org/) or [Docker](https://hub.docker.com/_/phpmyadmin).

**Note**: repository is private. You should contact [ArielP](https://github.com/arielyako) to clone the repository.

### Configuration File
Apart from confidential information, configuration file also handle the experiment design. Scaling the experiment design is as easy as modifying the configuration file. The configuration file is stored in <code>/cmFunction/configFile.py</code>. The detail of experiment design:
- minimum photo uploaded
- writing topics
- Learning activity JSON structure:
    - title (string)
    - route (string)
    - icon (string)
    - explanation (string)
    - participant groups (string list)
- Pre-test time limit
- Post-tes time limit
- tools
- visual configuration
    - image placeholder

### Models
#### List of Local Models
1. [BLIP Image Captioning Large](https://huggingface.co/Salesforce/blip-image-captioning-large)
#### Setting Up Local Models
1. make a new directory named 'Model' in the repository
1. Inside Model directory, create folders corresponds to the model name
1. Download the models from [HuggingFace](https://huggingface.co/)
1. Put the models, processors, etc. inside the respective folder

### Running Development Build
1. Run phpmyadmin on XAMPP or Docker
1. Mode to directory folder <code>cd "directory"</code>
1. Activate virtual environment <code>.venv/Scripts/activate</code>
1. Run the application <code>flask run --debug --host:127.0.0.1:5000</code>

### System Documentation
The system design is documented using Universal Modelling Language (UML). Please contact [Ariel](https://github.com/arielyako) or read his thesis to find the UML.