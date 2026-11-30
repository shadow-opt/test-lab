cmake_minimum_required(VERSION 3.16)
project(test_lab LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(MSVC)
    add_compile_options(/W4 /utf-8)
else()
    add_compile_options(-Wall -Wextra -Wpedantic)
endif()

enable_testing()

set(COURSE_THIRD_PARTY_DIR ${CMAKE_CURRENT_SOURCE_DIR}/third_party)

add_subdirectory(common)

if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/lab1-cpp-oop/CMakeLists.txt)
    add_subdirectory(lab1-cpp-oop)
endif()

if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/lab2-persistence/CMakeLists.txt)
    add_subdirectory(lab2-persistence)
endif()

if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/proj-gitlet/CMakeLists.txt)
    add_subdirectory(proj-gitlet)
endif()
