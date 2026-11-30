add_library(course_utils STATIC
    src/Utils.cpp
)

target_include_directories(course_utils PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(course_utils PUBLIC cxx_std_17)
