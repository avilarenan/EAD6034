# C-CAPM multivariado: reprodução auditável de De Genaro e Astorino (2022).
# Entrada: Rscript de_genaro.R [pasta dos resultados]; executar.py prepara dados_brasil.csv.
suppressPackageStartupMessages(library(gmm))
options(digits=15)
args <- commandArgs(trailingOnly=TRUE)
out <- if (length(args)) args[1] else "resultados"
dir.create(out,showWarnings=FALSE,recursive=TRUE)
reference <- "dados/de_genaro/Data_CCAPM.csv"
stopifnot(unname(tools::md5sum(reference)) == "dba25088fca387bfcee392514c0862f1")
d <- read.csv(reference)
date <- as.Date(d$Date,"%m/%d/%Y")
stopifnot(identical(date,seq(as.Date("1959-02-01"),as.Date("1993-11-01"),by="month")),
          all(is.finite(as.matrix(d[,-1]))),all(d$CONS>0))
r <- sweep(as.matrix(d[paste0("R",1:10)]),1,d$RF)
x <- cbind(d$CONS,1+d$RF,r)
lagged <- cbind(x[-1,],lag=d$CONS[-nrow(d)])
mom <- function(parm,x) {
  sdf <- parm[1]*x[,1]^(-parm[2])
  cbind(sdf*x[,2]-1, sdf*x[,-(1:2),drop=FALSE])
}
mom_lag <- function(parm,x) {
  p <- ncol(x)
  e <- mom(parm,x[,-p,drop=FALSE])
  cbind(e, e*x[,p])
}
start <- c(beta=1,gamma=5)
fit <- function(fun, x, type, vcov="iid", t0=start) {
  gmm(fun,x,t0=t0,type=type,vcov=vcov,optfct="optim")
}
record <- function(f, variant, method, matrix, mfun, dates, weight="iid") {
  p <- coef(f); j <- as.numeric(specTest(f)$test)
  n <- nrow(matrix); k <- ncol(mfun(p,matrix))
  stopifnot(length(j)==2, isTRUE(all.equal(j[2], pchisq(j[1],k-2,lower.tail=FALSE))))
  code <- f$algoInfo$convergence
  if (length(code)!=1L) code <- NA_integer_
  data.frame(variant,method,vcov=weight,n,first=dates[1],last=tail(dates,1),moments=k,df=k-2,
             beta=unname(p[1]),gamma=unname(p[2]),se_beta=unname(sqrt(diag(vcov(f)))[1]),
             se_gamma=unname(sqrt(diag(vcov(f)))[2]),j=j[1],p_value=j[2],optimizer_code=code)
}
rows <- list()
add <- function(f,variant,method,m,fun,dates,weight="iid") {
  rows[[length(rows)+1L]] <<- record(f,variant,method,m,fun,dates,weight)
}
series <- function(fun,m,dates,variant,w="iid",cue=TRUE) {
  a <- fit(fun,m,"twoStep",w)
  b <- fit(fun,m,"iterative",w)
  add(a,variant,"twoStep",m,fun,dates,w); add(b,variant,"iterative",m,fun,dates,w)
  if (cue) add(fit(fun,m,"cue",w,coef(b)),variant,"cue",m,fun,dates,w)
  invisible(a)
}
base <- series(mom,x,date,"tabela1_original")
# Literal: with the 12-column matrix eulerDataJ.mat, R10 is treated as the
# instrument instead of lagged consumption, and drops out as a test asset.
add(fit(mom_lag,x,"twoStep"),"tabela2_literal","twoStep",x,mom_lag,date)
series(mom_lag,lagged,date[-1],"tabela2_consumo_defasado")
series(mom,x[-1,],date[-1],"constante_amostra_comum")
series(mom,x[-1,],date[-1],"constante_amostra_comum_HAC","HAC",FALSE)
series(mom_lag,lagged,date[-1],"consumo_defasado_HAC","HAC",FALSE)
# Figura 1: os autores usam os parâmetros do primeiro passo (W=I).
theta <- base$initTheta
stopifnot(length(theta)==2)
sdf <- theta[1]*d$CONS^(-theta[2])
pred <- -drop(cov(sdf,r))/mean(sdf)
obs <- colMeans(r)
pricing <- data.frame(portfolio=colnames(r),observed_monthly=unname(obs),predicted_monthly=pred,
                      error_monthly=unname(obs)-pred,observed_annualized=(1+unname(obs))^12-1,
                      predicted_annualized=(1+pred)^12-1)
write.csv(pricing,file.path(out,"de_genaro_pricing.csv"),row.names=FALSE)
write.csv(do.call(rbind,rows),file.path(out,"de_genaro_estimas.csv"),row.names=FALSE)

# Ponte brasileira: dois ativos, mesma amostra e mesmo estimador. A Selic
# acumulada observada é proxy ex post, não um ativo real livre de risco.
br <- read.csv(file.path(out,"dados_brasil_selic.csv"))
obr <- br[br$quarter >= "2001Q4",]
mbr <- cbind(obr$gross_cons_growth,obr$gross_real_selic,obr$gross_real_return-obr$gross_real_selic,
             lag2=obr$cons_lag2,lag3=obr$cons_lag3)
stopifnot(nrow(obr)==100,all(is.finite(mbr)))
oneasset <- function(p,x) {
  e <- p[1]*x[,1]^(-p[2])*x[,2]-1
  cbind(e,e*x[,3],e*x[,4])
}
twoassets <- function(p,x) {
  e <- mom(p,x[,1:3])
  cbind(e,e*x[,4],e*x[,5])
}
b1 <- cbind(mbr[,1],obr$gross_real_return,mbr[,4:5])
br_fit <- function(fun,m,name) {
  f <- fit(fun,m,"twoStep","HAC")
  record(f,name,"twoStep",m,fun,obr$quarter,"HAC")
}
write.csv(rbind(br_fit(oneasset,b1,"ibovespa"),br_fit(twoassets,mbr,"ibovespa_e_selic")),
          file.path(out,"de_genaro_brasil.csv"),row.names=FALSE)

writeLines(c(R.version.string,paste("gmm",packageVersion("gmm")),
             paste("sandwich",packageVersion("sandwich"))),file.path(out,"de_genaro_versoes.txt"))
