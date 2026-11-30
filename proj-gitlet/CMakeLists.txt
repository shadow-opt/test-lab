add_executable(gitlet
    src/main.cpp
    src/Repository.cpp
)

target_include_directories(gitlet PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(gitlet PRIVATE
    course_utils
)

target_compile_features(gitlet PRIVATE cxx_std_17)
