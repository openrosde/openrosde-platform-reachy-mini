# General guidelines and recommendations for writing 'Dockerfile':
# https://docs.docker.com/engine/userguide/eng-image/dockerfile_best-practices/

################################################################################

# Inherit from the OpenRoSDE base image of ROS 2 which provides all common tools.
ARG OPENROSDE_BASE_IMAGE=ghcr.io/openrosde/openrosde-base-ros2:main
FROM ${OPENROSDE_BASE_IMAGE}

################################################################################

# Install the Reachy Mini robot ROS 2 dependencies.
# https://github.com/socialminds-ai/reachy-mini-ros2

# Add the package repository of the SocialMinds Lab of IIIA-CSIC, which releases the driver, since the ROS 2 repositories do not.
# The checksum pins the signing key, and the preferences let this repository provide its own packages alone, never another version of a package of Ubuntu or of ROS 2.
ADD --checksum=sha256:d434514d408e623a28de9a7dae95d5c391ef6cf2d75183cb994c55ed026cd8da --chmod=644 https://socialminds.doc.iiia.csic.es/apt/public.key /etc/apt/keyrings/socialminds.asc
RUN echo "deb [signed-by=/etc/apt/keyrings/socialminds.asc] https://socialminds.doc.iiia.csic.es/apt lyrical main" > /etc/apt/sources.list.d/socialminds.list \
  && printf '%s\n' \
    "Package: *" "Pin: origin socialminds.doc.iiia.csic.es" "Pin-Priority: -1" "" \
    "Package: socialminds-ros-lyrical-*" "Pin: origin socialminds.doc.iiia.csic.es" "Pin-Priority: 500" \
    > /etc/apt/preferences.d/socialminds

# Gather the driver of the robot, its model, its recorded motions, and the plugin that decodes the images of its camera.
# The repository keeps only the newest version of its packages, so a pinned version would stop the build at its next release, and the checks of this platform passed with the version 1.13.0.
RUN apt-get update && apt-get install -y --no-install-recommends \
  python3-venv \
  ros-lyrical-ffmpeg-image-transport \
  socialminds-ros-lyrical-reachy-mini-description \
  socialminds-ros-lyrical-reachy-mini-driver-cpp \
  && apt-get clean && rm -rf /var/lib/apt/lists/*

################################################################################

# Install MuJoCo in a Python environment of its own, which also sees the Python packages of the system and of ROS 2.
# https://github.com/google-deepmind/mujoco
RUN python3 -m venv --system-site-packages /opt/mujoco/.venv \
  && /opt/mujoco/.venv/bin/pip install --no-cache-dir --only-binary :all: mujoco==4.2.0

# Gather the MuJoCo model of the robot from the Python package of its maker, Pollen Robotics, with its license, and nothing else of the package.
# https://github.com/pollen-robotics/reachy_mini
ADD --checksum=sha256:1587129ec518bfbeab7837ba2e43995a621afe6e4be728bb1e0e1d4d6b363d39 https://files.pythonhosted.org/packages/py3/r/reachy-mini/reachy_mini-1.16.0-py3-none-any.whl /tmp/reachy_mini/reachy_mini.whl
RUN python3 -I -m zipfile -e /tmp/reachy_mini/reachy_mini.whl /tmp/reachy_mini/wheel \
  && mkdir -p /opt/mujoco/reachy_mini \
  && cp -r /tmp/reachy_mini/wheel/reachy_mini/descriptions/reachy_mini/mjcf /opt/mujoco/reachy_mini/ \
  && cp /tmp/reachy_mini/wheel/reachy_mini-1.16.0.dist-info/licenses/LICENSE /opt/mujoco/reachy_mini/ \
  && rm -rf /tmp/reachy_mini

################################################################################

# Set the platform identifier as an environment variable.
ARG OPENROSDE_ROBOT_PLATFORM=reachy-mini-ros2
ENV OPENROSDE_ROBOT_PLATFORM=${OPENROSDE_ROBOT_PLATFORM}

# Pass variables for version traceability.
ARG OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA
ENV OPENROSDE_DOCKER_IMAGE_VERSION=${OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA}
