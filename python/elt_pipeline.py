import subprocess

from config import server, database, sql_script


def run_elt_pipeline():
    #Execute SQL script

    command = [
        "sqlcmd",
        "-S", server,
        "-d", database,
        "-E",
        "-i", str(sql_script),
        "-b",
        "-W",
        "-s", "|"
    ]

    try:
        subprocess.run(command, check=True, timeout=120)
        print("ELT pipeline executed successfully!")

    except subprocess.CalledProcessError as error:
        print(f"Pipeline failed: {error}")
        raise


def main():
    run_elt_pipeline()


if __name__ == "__main__":
    main()