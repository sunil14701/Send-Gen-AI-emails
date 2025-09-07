import requests
import yaml
import json 

def generate_config():
    try:
        # Get active ngrok tunnels from local API
        tunnels = requests.get("http://127.0.0.1:4040/api/tunnels").json()
        # print(tunnels)

        urls = {t["name"] :t["public_url"] for t in tunnels.get("tunnels", [])}
        print(urls)

        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f) or {}

        # Update only the ngrok_urls key
        config["ngrok_HTTP_URLS"] = urls

        # # Save back to config.yaml
        # with open("config.yaml", "w") as f:
        #     yaml.dump(config, f, default_flow_style=False)

        # print("✅ config.yaml updated successfully!")

         # also dump JSON for frontend
        with open("config.json", "w") as f:
            json.dump(config, f, indent=2)

        print("✅ config.yaml + config.json updated")
    except Exception as e:
        print("❌ Error generating config.yaml:", e)


if __name__ == "__main__":
    generate_config()
