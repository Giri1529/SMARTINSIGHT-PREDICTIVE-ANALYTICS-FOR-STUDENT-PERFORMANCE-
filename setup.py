from setuptools import find_packages,setup
from typing import List

HYPEN_E_DOT = '-e .'
def get_requirements(file_path:str)->List[str]:
    '''
    this function will return a list of requirements
    '''
    requirements = []
    with open(file_path) as file_obj:
       requirements = file_obj.readlines()
       requirements = [req.replace("\n","") for req in requirements]


       if HYPEN_E_DOT in requirements:
           requirements.remove(HYPEN_E_DOT)
    return requirements


setup(
    name='student-performance-prediction',
    version='1.0.0',
    author='K Nikhil Kumar',
    author_email='kunuturunikhil313@gmail.com',  # Replace with your actual email
    description='Department-wise Student Failure Prediction System with Explainable AI',
    packages=find_packages(),
    install_requires=get_requirements('requirements.txt'),
)