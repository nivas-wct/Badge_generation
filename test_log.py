from services.logo.logo_downloader import LogoDownloader


def main():
    downloader = LogoDownloader()

    logo = downloader.download_logo("microsoft.com")

    print(logo)


if __name__ == "__main__":
    main()