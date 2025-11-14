from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import os
import zipfile
import random
import base64
import markdown
import shutil as sh
from main import CORRELATIONS

app = Flask(__name__)
socketio = SocketIO(app, ping_timeout=400, ping_interval=100, max_http_buffer_size=500 * 1024 * 1024)

def get_file_extension(file_path):
    _, extension = os.path.splitext(file_path)
    return extension.lower() 

@socketio.on("connect")
def connect():
    emit("return_output", {"message": "Client Connected"})

@socketio.on("disconnect")
def disconnect():
    emit("return_output", {"message": "Client Disconnected"})

@app.route('/')
def index_page():
    try:
        with open('README.md', 'r') as r:
            readme_file = r.read()
            html = markdown.markdown(readme_file)

    except FileNotFoundError:
        with open('README.MD', 'r') as r:
            readme_file = r.read()
            html = markdown.markdown(readme_file)

    return render_template('index.html', readme=html)

@socketio.on('file_upload')
def handle_file_upload(data):
    emit("return_output", {"message": f"Initiating"})
    socketio.sleep(1)

    file_data = data['file_data']
    file_name = data['file_name']
    reference_data = data['reference_data']
    reference_name = data['reference_name']

    folder_name = str(random.randint(1, 1000000))
    print(folder_name)
    os.mkdir(folder_name)

    if reference_name and reference_data:
        os.mkdir(f'{folder_name}/reference')
        file_extension = get_file_extension(file_name)
        
        file_dir_name = f'{folder_name}/{file_name}'
        ref_dir_name = f'{folder_name}/reference/{reference_name}'

        with open(file_dir_name, "wb") as file:
            file.write(file_data)

        with open(ref_dir_name, "wb") as file:
            file.write(reference_data)

        
        socketio.sleep(1)
        corr_instance = CORRELATIONS(folder_name)
        error_code = corr_instance.add_file_to_dataframe(ref_dir_name, True)
        
        if error_code:
            emit("return_output", {"message": "Required headers not found,  Please upload text file with headers 'Probeset ID' and 'Chr'."})
            sh.rmtree(folder_name)
            return
            
        if len(corr_instance.reference_col) > 1:
            emit("return_output", {"message": "Multiple headers detected in reference text file.  Please upload reference text file with only single header."})
            sh.rmtree(folder_name)
            return
        
        if file_extension == '.txt':
            emit("return_output", {"message": "Text file detected"})
            emit("return_output", {"message": "Started Formatting"})
            socketio.sleep(1)

            corr_instance.add_file_to_dataframe(file_dir_name)
            socketio.sleep(1)
            emit("return_output", {"message": "Finsihed Formatting"})

        elif file_extension == '.zip':
            emit("return_output", {"message": "Zip file detected"})
            emit("return_output", {"message": "Unzipping file"})
            socketio.sleep(1)  

            with zipfile.ZipFile(file_dir_name, 'r') as zip_ref:
                zip_ref.extractall(folder_name)

            emit("return_output", {"message": "File unzipped"})
            socketio.sleep(1) 

            os_list_directory = os.listdir(folder_name)

            try:
                os_list_directory = sorted(os_list_directory, key=lambda x: int(x.split('_')[0]))
                emit("return_output", {"message": "Files sorted"})

            except:
                pass


            for filename in os_list_directory:
                filename_directory = os.path.join(folder_name, filename)

                try:
                    emit("return_output", {"message": f"Parsing {filename_directory}"})
                    socketio.sleep(1)
                    corr_instance.add_file_to_dataframe(filename_directory)
                    socketio.sleep(1)
                    emit("return_output", {"message": f"Completed parsing {filename_directory}"})

                except:
                    emit("return_output", {"message": f"{filename_directory} skipped"})

        else:
            emit("return_output", {"message": "Wrong file type detected"})
            
        emit("return_output", {"message": f"Started Correlations for {file_dir_name}"})
        socketio.sleep(1)
        corr_instance.format_excel() 
        socketio.sleep(1)

    else:
        file_extension = get_file_extension(file_name)
        directory_name = f'{folder_name}/{file_name}'

        with open(directory_name, "wb") as file:
            file.write(file_data)

        socketio.sleep(1)
        corr_instance = CORRELATIONS(folder_name)

        if file_extension == '.txt':
            emit("return_output", {"message": "Text file detected"})
            emit("return_output", {"message": "Started Formatting"})
            socketio.sleep(1)

            corr_instance.add_file_to_dataframe(directory_name)
            socketio.sleep(1) 
            emit("return_output", {"message": "Finsihed Formatting"})

        elif file_extension == '.zip':
            emit("return_output", {"message": "Zip file detected"})
            emit("return_output", {"message": "Unzipping file"})
            socketio.sleep(1)  

            with zipfile.ZipFile(directory_name, 'r') as zip_ref:
                zip_ref.extractall(folder_name)

            emit("return_output", {"message": "File unzipped"})
            socketio.sleep(1) 

            for filename in os.listdir(folder_name):
                filename_directory = os.path.join(folder_name, filename)

                try:
                    emit("return_output", {"message": f"Parsing {filename_directory}"})
                    socketio.sleep(1) 
                    corr_instance.add_file_to_dataframe(filename_directory)
                    socketio.sleep(1) 
                    emit("return_output", {"message": f"Parsing for {filename_directory} Complete"})

                except:
                    emit("return_output", {"message": f"{filename_directory} skipped"})

        else:
            emit("return_output", {"message": "Wrong file type detected"})
            
        socketio.sleep(1) 
        emit("return_output", {"message": "Starting Correlations..."})
        socketio.sleep(1) 
        corr_instance.format_excel() 
        socketio.sleep(1) 
        emit("return_output", {"message": "Finished Correlations..."})
        socketio.sleep(1) 

    emit("return_output", {"message": "Started graph generation..."})
    socketio.sleep(1) 
    
    emit("return_output", {"message": "Finished graph generation..."})
    socketio.sleep(1)

    with zipfile.ZipFile(f'{folder_name}.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(f'{folder_name}/'):
            for file in files:
                try:
                    zipf.write(f'{folder_name}/' + file)
                except FileNotFoundError:
                    pass

    emit("return_output", {"message": "Zipping output files..."})
    socketio.sleep(1)

    with open(f'{folder_name}.zip', 'rb') as file:
        zip_data = file.read()
        encoded_zip_data = base64.b64encode(zip_data).decode('utf-8')

    os.remove(f'{folder_name}.zip')
    sh.rmtree(folder_name)
    emit("return_output", {"message": "Removing files and sending Zip file"})
    emit("return_file", encoded_zip_data)
    emit("return_output", {"message": "Done"})
    socketio.sleep(1)

if __name__ == '__main__':
    socketio.run(app, port=5003, host='0.0.0.0', debug=True)