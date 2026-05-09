import os
import requests

# Full list of QR code URLs
urls = [
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2F1kqfsU3FCmWsu3Ny7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FY3YVRH9iQb7SnCHq6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2Fb3GZYL9RZ6iut6BP8",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FBMpt4RVNNx9uzrns7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FqH7hXZ92KAQbmjLM9",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FMvxKofnpdnqJ5xSL9",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FuSRv82RQL7u7LJAS6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FYeLQEGTxLVbKFPEb8",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FmooYbakBBknrq2uV7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2F5aEuLrrTBFu9CVor6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FkXKgrgLz6Pwx8yae7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2F2Kzh4PtWjSmpKmC7A",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FcT3CXoaTQ9eurd8s6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FmWe9az1chZpociNeA",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2F4tcQH18DNkB2KTjt9%3Fg_st%3Dipc",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FTK3fXs32DcD61ok28",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FNT2cyFHRNG1VtxE27",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FGFSYyxn7nRuzoA9y5",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2Fe1U9KCCc7ydBKKLA7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FiwvpEJ5tMEanfSym7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.apple.com%2Fplace%3Faddress%3D3000%2520W%2520Fullerton%2520Ave%2C%2520Chicago%2C%2520IL%2520%252060647%2C%2520United%2520States%26coordinate%3D41.925155%2C-87.702551%26name%3DPizza%2520Lobo%26place-id%3DID3BEB2FC59730762%26map%3Dexplore",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.apple.com%2Fplace%3Faddress%3D1480%2520W%2520Berwyn%2520Ave%2C%2520Chicago%2C%2520IL%2520%252060640%2C%2520United%2520States%26coordinate%3D41.978152%2C-87.667938%26name%3DPaper%2520%2526%2520Pencil%26place-id%3DIC83D87D5F5A10446%26map%3Dexplore",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FbMRmXc8rr3TJfX5SA",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FU2EpZrXY3vTUyTHr8",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FFCrPFBsywk9G8JYX9",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2Fu3Y6zvCfzgVN4E2w6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FNHx5nLSEZGKasWp6A",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FtD8cwVnzEA6pH4Rz7",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FtT3WyVuZQhMNMX6SA",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FZQqADW7R7BgQ33rv6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FUQ1sxodYVVRtr1Zw5",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FZq8xhqnwAtbi1GMu9",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FwfoAkVKNk8Cp72y37",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FKnNd8TC16JCfYmmG9",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FH7qwv1fDKZqR1RPF6",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FVVMMKFAvN9JT4b5bA",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FPJYp8D6qj27BAddz5",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FEa2S3bV6idMtv8YD9%3Fg_st%3Dic",
    "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https%3A%2F%2Fmaps.app.goo.gl%2FT6LMsetz9GYTrTyv9"
]

# Save path
download_folder = "/Users/dariel/Projects/transitreciept/img"
os.makedirs(download_folder, exist_ok=True)

# Download each QR code and save as N.png
for i, url in enumerate(urls, start=1):
    filename = os.path.join(download_folder, f"{i}.png")
    try:
        response = requests.get(url)
        response.raise_for_status()
        with open(filename, "wb") as f:
            f.write(response.content)
        print(f"Saved {filename}")
    except Exception as e:
        print(f"Failed to download {url}: {e}")
