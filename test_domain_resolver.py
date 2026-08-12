from services.logo.domain_resolver import DomainResolver


def main():

    resolver = DomainResolver()

    domain = resolver.resolve("Microsoft")

    print(domain)


if __name__ == "__main__":
    main()