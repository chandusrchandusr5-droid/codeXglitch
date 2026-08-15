from setuptools import setup, find_packages

setup(
    name="codeXglitch",
    version="1.0.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "codexglitch=codexglitch.cli:main",
        ],
    },
)
