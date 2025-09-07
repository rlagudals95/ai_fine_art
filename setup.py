from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-artist",
    version="1.0.0",
    author="AI Artist Team",
    author_email="contact@ai-artist.com",
    description="AI-powered artistic style transfer tool optimized for Apple Silicon",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-artist",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: MacOS :: MacOS X",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Graphics :: Graphics Conversion",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "isort>=5.10.0",
            "mypy>=0.991",
            "flake8>=5.0.0",
        ],
        "gui": [
            "electron>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-artist=ai_artist.main:main",
            "ai-artist-train=ai_artist.training.cli:main",
            "ai-artist-api=ai_artist.api.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "ai_artist": ["assets/*", "templates/*", "static/*"],
    },
)
