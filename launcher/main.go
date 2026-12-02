package main

import (
 "archive/zip"
 "bytes"
 _ "embed"
 "encoding/json"
 "fmt"
 "io"
 "os"
 "os/exec"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
)

//go:embed payload.zip
var payload []byte
var version = "dev"
var snowflake = regexp.MustCompile("^[1-9][0-9]{0,19}$")
var envName = regexp.MustCompile("^[A-Za-z_][A-Za-z0-9_]*$")

func main() {
 if err := run(); err != nil { fmt.Fprintln(os.Stderr, "OWChristmas:", err); os.Exit(1) }
}
func run() error {
 exe, err := os.Executable(); if err != nil { return err }
 root := filepath.Dir(exe)
 if err := os.Chdir(root); err != nil { return err }
 archive, err := zip.NewReader(bytes.NewReader(payload), int64(len(payload))); if err != nil { return err }
 base := filepath.Join(root, ".owchristmas-runtime")
 target := filepath.Join(base, version+"-"+runtime.GOOS+"-"+runtime.GOARCH)
 if _, err := os.Stat(filepath.Join(target, ".complete")); os.IsNotExist(err) {
  if err := os.MkdirAll(base, 0755); err != nil { return err }
  temp, err := os.MkdirTemp(base, ".extract-"); if err != nil { return err }
  defer os.RemoveAll(temp)
  for _, f := range archive.File {
   name := filepath.FromSlash(f.Name)
   if !filepath.IsLocal(name) { return fmt.Errorf("unsafe archive entry") }
   dst := filepath.Join(temp, name)
   if f.FileInfo().IsDir() { if err := os.MkdirAll(dst, 0755); err != nil { return err }; continue }
   if err := os.MkdirAll(filepath.Dir(dst),0755); err != nil { return err }
   mode := f.Mode().Perm(); if mode == 0 { mode = 0644 }
   if err := extract(f,dst,mode); err != nil { return err }
  }
  if err := os.WriteFile(filepath.Join(temp,".complete"),[]byte(version),0644); err != nil { return err }
  if err := os.Rename(temp,target); err != nil {
   if _, e := os.Stat(filepath.Join(target,".complete")); e != nil { return err }
  }
 } else if err != nil { return err }
 for _, pair := range [][2]string{{"config.example.yml","config.yml"},{"rewards.yml","rewards.yml"}} {
  if err := copyMissing(filepath.Join(target,"app",pair[0]),filepath.Join(root,pair[1])); err != nil { return err }
 }
 java := filepath.Join(target,"runtime","bin","java")
 if runtime.GOOS=="windows" { java += ".exe" }
 compiler := filepath.Join(target,"lib","OwIDE.jar")
 sdk := filepath.Join(target,"lib","owcord-runtime.jar")
 app := filepath.Join(target,"app")
 cmd := exec.Command(java,"-jar",compiler,"run",filepath.Join(app,"tools","export_config.ow"))
 cmd.Stderr=os.Stderr
 data, err := cmd.Output(); if err != nil { return fmt.Errorf("invalid config.yml: %w",err) }
 var config struct { Discord map[string]any `json:"discord"`; Storage map[string]any `json:"storage"` }
 if err := json.Unmarshal(data,&config); err != nil { return err }
 env := map[string]string{}
 provider, err := required(config.Storage,"provider"); if err != nil { return err }
 switch provider { case "sqlite","json","postgresql","mysql","mariadb","mongodb": default: return fmt.Errorf("unsupported storage provider") }
 env["OWCORD_STORAGE"]=provider
 keys := map[string]string{"sqlite-path":"OWCORD_STORAGE_SQLITE_PATH","data-dir":"OWCORD_DATA_DIR","jdbc-url":"OWCORD_STORAGE_JDBC_URL","user":"OWCORD_STORAGE_USER","mongo-uri":"OWCORD_STORAGE_MONGO_URI","mongo-database":"OWCORD_STORAGE_MONGO_DATABASE"}
 for k,d := range keys { if _,ok:=config.Storage[k];ok { v,e:=required(config.Storage,k);if e!=nil{return e};env[d]=v } }
 cp:=compiler+string(os.PathListSeparator)+sdk
 invoke:=func(file string) error {
  c:=exec.Command(java,"-cp",cp,"dev.oreo.Main","run",filepath.Join(app,file))
  c.Env=mergedEnv(env);c.Stdin=os.Stdin;c.Stdout=os.Stdout;c.Stderr=os.Stderr
  return c.Run()
 }
 if provider=="sqlite" {
  if err:=invoke("tools/init_storage.ow");err!=nil{return fmt.Errorf("SQLite initialization: %w",err)}
 }
 if len(os.Args)==2 && os.Args[1]=="--init" { fmt.Println("OWChristmas files initialized.");return nil }
 if len(os.Args)!=1 { return fmt.Errorf("usage: OWChristmas [--init]") }
 for k,d:=range map[string]string{"application-id":"DISCORD_APPLICATION_ID","guild-id":"DISCORD_GUILD_ID"} {
  v,e:=required(config.Discord,k);if e!=nil||!snowflake.MatchString(v){return fmt.Errorf("edit config.yml: invalid Discord %s",k)};env[d]=v
 }
 v,e:=required(config.Discord,"gateway-intents");if e!=nil{return e};env["OWCORD_GATEWAY_INTENTS"]=v
 token,e:=secret(config.Discord,"token-env");if e!=nil{return e};env["DISCORD_BOT_TOKEN"]=token
 if _,ok:=config.Storage["password-env"];ok{p,e:=secret(config.Storage,"password-env");if e!=nil{return e};env["OWCORD_STORAGE_PASSWORD"]=p}
 return invoke("main.ow")
}
func extract(f *zip.File,dst string,mode os.FileMode) error {
 in,e:=f.Open();if e!=nil{return e};defer in.Close()
 out,e:=os.OpenFile(dst,os.O_CREATE|os.O_EXCL|os.O_WRONLY,mode);if e!=nil{return e}
 _,e=io.Copy(out,in);closeErr:=out.Close();if e!=nil{return e};return closeErr
}
func copyMissing(src,dst string) error {
 if _,e:=os.Lstat(dst);e==nil{return nil}else if !os.IsNotExist(e){return e}
 in,e:=os.Open(src);if e!=nil{return e};defer in.Close()
 out,e:=os.OpenFile(dst,os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if os.IsExist(e){return nil};if e!=nil{return e}
 _,e=io.Copy(out,in);c:=out.Close();if e!=nil{os.Remove(dst);return e};return c
}
func required(m map[string]any,k string)(string,error){s,ok:=m[k].(string);if !ok||strings.TrimSpace(s)==""{return "",fmt.Errorf("missing or invalid %s",k)};return s,nil}
func secret(m map[string]any,k string)(string,error){n,e:=required(m,k);if e!=nil{return "",e};if !envName.MatchString(n)||os.Getenv(n)==""{return "",fmt.Errorf("set environment variable named by %s in config.yml",k)};return os.Getenv(n),nil}
func mergedEnv(overrides map[string]string)[]string{
 result:=[]string{}
 for _,entry:=range os.Environ(){key,_,_:=strings.Cut(entry,"=");key=strings.ToUpper(key);if _,ok:=overrides[key];!ok && !strings.HasPrefix(key,"OWCORD_STORAGE_") && key!="OWCORD_DATA_DIR"{result=append(result,entry)}}
 for k,v:=range overrides{result=append(result,k+"="+v)};return result
}
