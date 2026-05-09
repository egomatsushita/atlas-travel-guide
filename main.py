from dotenv import load_dotenv

from atlas.guide import AtlasGuide

load_dotenv()

def main():
    try:
        atlas = AtlasGuide()
    except EnvironmentError as e:
        print(f"\n{e}")
        return

    atlas.run_chat()


if __name__ == "__main__":
    main()
