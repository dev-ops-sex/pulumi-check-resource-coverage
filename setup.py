from setuptools import setup, find_packages

setup(
    name='pulumi-coverage-checker',
    version='1.0.0',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'click>=8.0.0',
        'boto3>=1.26.0',
        'azure-mgmt-resource>=21.0.0',
        'azure-identity>=1.12.0',
        'google-cloud-asset>=3.0.0',
        'google-cloud-resourcemanager>=1.0.0',
        'jinja2>=3.0.0',
    ],
    entry_points={
        'console_scripts': [
            'pulumi-coverage=cli:cli',
        ],
    },
    python_requires='>=3.8',
    author='DevOps Team',
    description='Analyze Pulumi resource coverage across cloud providers',
    keywords='pulumi, cloud, coverage, aws, azure, gcp',
)
