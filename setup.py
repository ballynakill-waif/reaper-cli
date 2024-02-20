from setuptools import setup

setup(
        name='rcli',
        description='a reaper remote control cli',
        version='0.0.1',
        long_description='a reaper remote control cli for controling transport, \
                and setup controls from the terminal',
        py_modules=['main'],
        packages=['packages'],
        author='Laurence Allan Lawlor',
        author_email='laurencelawlor@gmail.com',
        install_requires=[
            'Click',
            'click-completion',
            'python-reapy',
            'reathon',
            'reapy-boost',
            'rich',
            'pretty_errors',
            'ipython'],
        entry_points={
            'console_scripts': [
                'rcli = main:cli' ],
            },
        )







