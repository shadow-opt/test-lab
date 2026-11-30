add_library(dungeon_lib STATIC
    src/Entity.cpp
    src/Inventory.cpp
    src/Arena.cpp
)

target_include_directories(dungeon_lib PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(dungeon_lib PUBLIC cxx_std_17)

add_executable(dungeon_demo
    src/main.cpp
)
target_link_libraries(dungeon_demo PRIVATE dungeon_lib)

add_executable(lab1_public_tests
    tests/test_lab1_public.cpp
)
target_link_libraries(lab1_public_tests PRIVATE dungeon_lib)
target_include_directories(lab1_public_tests PRIVATE ${COURSE_THIRD_PARTY_DIR})

add_test(NAME lab1_public_tests COMMAND lab1_public_tests)
