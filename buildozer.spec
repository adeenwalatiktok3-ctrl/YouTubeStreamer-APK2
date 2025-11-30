[app]

# Application title
title = YouTube Live Streamer

# Package name
package.name = youtubestreamer

# Package domain
package.domain = org.youtubestreamer

# Source directory
source.dir = .

# Source inclusions
source.include_exts = py,png,jpg,kv,atlas,ttf

# Version
version = 1.0.0

# Required permissions
requirements = python3,kivy,android,requests

# Permissions
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# Features
android.features = android.hardware.camera

# Orientation
orientation = portrait

# Fullscreen
fullscreen = 0

# Android specific
android.api = 31
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

# Architecture
android.archs = arm64-v8a,armeabi-v7a

# Java class name
android.entrypoint = org.kivy.android.PythonActivity

[buildozer]

# Log level
log_level = 2

# Warn on root
warn_on_root = 1

# Build directory
build_dir = .buildozer

# Bin directory
bin_dir = ./bin
