import json, glob, io, re, os, sys

os.chdir(r"C:/Users/T14/Documents/GitHub/com.weapon.insurecrm")
deps = json.load(open(".flutter-plugins-dependencies", encoding="utf-8"))
paths = [p["path"] for p in deps["plugins"]["android"]]

kotlin_opts_17 = """    kotlinOptions {
        jvmTarget = JavaVersion.VERSION_17.toString()
    }"""
kotlin_opts_str = """    kotlinOptions {
        jvmTarget = '17'
    }"""
kotlin_opts_str_dq = """    kotlinOptions {
        jvmTarget = "17"
    }"""
replacement = """    kotlin {
        compilerOptions {
            jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
        }
    }"""

for base in paths:
    for f in glob.glob(base + "/android/build.gradle*"):
        s = orig = io.open(f, encoding="utf-8").read()
        s = s.replace("jcenter()", "mavenCentral()")
        # remove kotlin-android plugin application lines
        s = re.sub(r"[ \t]*apply plugin:\s*['\"](?:kotlin-android|org\.jetbrains\.kotlin\.android)['\"][^\n]*\n", "", s)
        s = re.sub(r"[ \t]*id\(['\"](?:kotlin-android|org\.jetbrains\.kotlin\.android)['\"]\)[^\n]*\n", "", s)
        s = re.sub(r"[ \t]*id ['\"](?:kotlin-android|org\.jetbrains\.kotlin\.android)['\"][^\n]*\n", "", s)
        # convert any kotlinOptions block inside android{} to built-in Kotlin
        # compilerOptions DSL, preserving the original jvmTarget value
        def _convert(m):
            indent = m.group(1)
            target = m.group(2).strip()
            if target.startswith("JavaVersion."):
                target = "JvmTarget.fromJavaVersion(%s)" % target
            else:
                target = "JvmTarget.fromTarget(%s)" % target
            return (
                indent + "kotlin {\n"
                + indent + "    compilerOptions {\n"
                + indent + "        jvmTarget = org.jetbrains.kotlin.gradle.dsl." + target + "\n"
                + indent + "    }\n"
                + indent + "}"
            )
        s = re.sub(
            r"([ \t]*)kotlinOptions \{\n[ \t]+jvmTarget = ([^\n]+)\n[ \t]*\}",
            _convert,
            s,
        )
        if s != orig:
            io.open(f, "w", encoding="utf-8").write(s)
            print("patched:", f)
