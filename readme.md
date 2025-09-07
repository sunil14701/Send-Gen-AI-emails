http://127.0.0.1:4040/api/tunnels -> to get dynamic urls

ngrok start --all --config=ngrok.yaml

python3 python3 generate_ngrok_http_url.py 

uvicorn main:app --reload --port 8000 -> in venv 

python3 -m http.server 8001

ngrok FE port exposed: config.json -> frontend http url

