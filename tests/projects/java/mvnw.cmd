@REM ----------------------------------------------------------------------------
@REM Maven Start Up Batch script
@REM ----------------------------------------------------------------------------
@echo off
setlocal

set "BASEDIR=%~dp0"
set "MAVEN_WRAPPER_PROPERTIES=%BASEDIR%.mvn\wrapper\maven-wrapper.properties"
set "MAVEN_HOME=%USERPROFILE%\.m2\wrapper\dists\apache-maven-3.9.6-bin"
set "MAVEN_EXE=%MAVEN_HOME%\apache-maven-3.9.6\bin\mvn.cmd"
set "MAVEN_DOWNLOAD_URL=https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.6/apache-maven-3.9.6-bin.zip"

if not exist "%MAVEN_EXE%" (
  echo Downloading Apache Maven 3.9.6...
  if not exist "%MAVEN_HOME%" mkdir "%MAVEN_HOME%"
  set "TMPZIP=%TEMP%\maven-download.zip"
  powershell -Command "& { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (New-Object Net.WebClient).DownloadFile('%MAVEN_DOWNLOAD_URL%', '%TEMP%\maven-download.zip') }"
  powershell -Command "Expand-Archive -Path '%TEMP%\maven-download.zip' -DestinationPath '%MAVEN_HOME%' -Force"
  del "%TEMP%\maven-download.zip"
)

"%MAVEN_EXE%" %*
