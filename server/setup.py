from setuptools import setup, find_packages

setup(
    name="eisenbahn-server",
    version="0.1.0",
    description="WebSocket server for controlling a miniature train on Raspberry Pi",
    author="",
    author_email="",
    packages=find_packages(),
    py_modules=["main"],
    install_requires=[
        "websockets>=13.0",
        "RPi.GPIO>=0.7.1",
    ],
    entry_points={
        "console_scripts": [
            "eisenbahn-server=main:run",
        ],
    },
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
