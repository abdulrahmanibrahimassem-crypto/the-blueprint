from setuptools import setup, find_packages

setup(
    name="shield_toolkit",
    version="1.0.0",
    author="The Blueprint",
    description="A Web-based OSINT & Image Metadata Security Toolkit",
    packages=find_packages(),
    include_package_data=True,
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
)
