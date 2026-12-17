# -*- coding: utf-8 -*-
"""
Created on Thu Nov 30 23:36:19 2023

@author: Johannes H. Uhl et al.
"""

import os
import geopandas as gp
import numpy as np
from osgeo import gdal
import scipy.stats
import time
import rasterio

buildings = 'PATH TO 3DBAG BUILDING FOOTPRINT DATA' # from https://3dbag.fsn1.your-objectstorage.com/v20250903/3dbag_nl.gpkg.zip
gdal_edit = 'gdal_edit.py' #path to gdal_edit if not declared in conda environment
gdalwarp = 'gdalwarp.exe'#path to gdalwarp if not declared in conda environment
stepsize=10 #time interval between epochs
years=np.arange(1900,2021,stepsize) #time range
outdir_production=r'.\HISDAC_NL' #folder for final outputs
year_built_column = 'oorspronke' #column in "buildings" GPKG that holds construction year information

## code block controls:
do_bufa_fbuy_etc=True ## produces all layers except MAX_GROWTH_EPOCH
do_age_stats=True ## produces MAX_GROWTH_EPOCH layers from stack
merge_res_nres=True ## produces the TOT layers by summing up RES and NRES
prepare_data_publication=True ## exports data with clean file names and structure for publication

### definition of output CRS and cell sizes. each item of targetgrids represents a combination of CRS, grid definiton, and cell size
targetgrids=[]
#################################################################################################################  GHS GRID MW 100m
template_raster = r'.\templates\ghs-built-s_100m_2020_nl_template.tif'  #GHSL grid template  
surface_folder=r'.\hisdac_nl_gridded_ghsl100' #folder to store output tifs. will be created by script
crs_grid = '+proj=moll +lon_0=0 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs +type=crs' #crs def of template_raster    
lry=5926700
lrx=536400    
ulx=246400
uly=6260600  
crsname='mw' #a name tag to be used in output files
output_cellsize=100 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])  
#################################################################################################################  GHS GRID MW 50m
template_raster = r'.\templates\ghs-built-s_100m_2020_nl_template.tif' #GHSL grid template 
surface_folder=r'.\hisdac_nl_gridded_ghsl50' #folder to store output tifs. will be created by script
crs_grid = '+proj=moll +lon_0=0 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs +type=crs' #crs def of template_raster    
lry=5926700
lrx=536400    
ulx=246400
uly=6260600  
crsname='mw50' #a name tag to be used in output files
output_cellsize=50 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])  
#################################################################################################################  LGN grid 100m
template_raster = r'.\templates\LGN2023.tif' #LGN template, to be downloaded from https://doi.org/10.4121/5338c598-6b00-4ae8-9355-80651428a8e4
surface_folder=r'.\hisdac_nl_gridded_lgn100' #folder to store output tifs. will be created by script
crs_grid = 28992 #crs def of template_raster    
lry=300000
lrx=280000    
ulx=0
uly=625000
crsname='amersfoort' #a name tag to be used in output files
output_cellsize=100 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])  
#################################################################################################################  LGN grid 50m
template_raster = r'.\templates\LGN2023.tif' #LGN template, to be downloaded from https://doi.org/10.4121/5338c598-6b00-4ae8-9355-80651428a8e4
surface_folder=r'.\hisdac_nl_gridded_lgn50' #folder to store output tifs. will be created by script
crs_grid = 28992 #crs def of template_raster    
lry=300000
lrx=280000    
ulx=0
uly=625000  
crsname='amersfoort' #a name tag to be used in output files
output_cellsize=50 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])      
#################################################################################################################  GHS GRID MW 
template_raster = r'.\templates\ESTAT_OBS-VALUE-T_2021_V1-0_nl_template.tif'  #eurostat population grid template  
surface_folder=r'.\hisdac_nl_gridded_eurostat100' #folder to store output tifs. will be created by script
crs_grid = 3035
ulx=3840464
uly=3427812    
lry=3044573
lrx=4156351  
crsname='eulaea' #a name tag to be used in output files
output_cellsize=100 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])       
#################################################################################################################     
template_raster = r'.\templates\ESTAT_OBS-VALUE-T_2021_V1-0_nl_template.tif' #eurostat population grid template     
surface_folder=r'.\hisdac_nl_gridded_eurostat50' #folder to store output tifs. will be created by script
crs_grid = 3035
ulx=3840464
uly=3427812    
lry=3044573
lrx=4156351  
crsname='eulaea' #a name tag to be used in output files
output_cellsize=50 #set to resolution of output, must nest in template resolution
targetgrids.append([template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize])       

#################################################################################################################
## dictionaries that define the subfolder names and file names of the final output files, encoding the CRS EPSG and resolution.
gridname_dict = {
    "hisdac_nl_gridded_ghsl100": "54009_100",
    "hisdac_nl_gridded_ghsl50": "54009_50",
    "hisdac_nl_gridded_lgn100": "28992_100",
    "hisdac_nl_gridded_lgn50": "28992_50",
    "hisdac_nl_gridded_eurostat100": "3035_100",
    "hisdac_nl_gridded_eurostat50": "3035_50"
}
subdir_dict = {
    "hisdac_nl_gridded_ghsl100": "HISDAC_NL_Mollweide_100m",
    "hisdac_nl_gridded_ghsl50": "HISDAC_NL_Mollweide_50m",
    "hisdac_nl_gridded_lgn100": "HISDAC_NL_Amersfoort_100m",
    "hisdac_nl_gridded_lgn50": "HISDAC_NL_Amersfoort_50m",
    "hisdac_nl_gridded_eurostat100": "HISDAC_NL_EuropeLAEA_100m",
    "hisdac_nl_gridded_eurostat50": "HISDAC_NL_EuropeLAEA_50m"
}    
#################################################################################################################
 
# helper function to create GeoTIFFs from numpy arrays
def rasterio_export(out_surface,out_file,template_raster,x_res,y_res):
    # Open multiband raster
    raster = rasterio.open(template_raster)
    
    print(raster.transform)
    transform = raster.transform * raster.transform.scale(
        (raster.width / out_surface.shape[-1]),
        (raster.height / out_surface.shape[-2]))  
    print(transform)
    
    kwargs = raster.meta
    kwargs.update(
        dtype=rasterio.int32,
        count=1,
        compress='lzw',
        transform=transform,
        width = out_surface.shape[-1],
        height = out_surface.shape[-2])
    with rasterio.open(out_file, 'w', **kwargs) as dst:
        dst.write_band(1, out_surface)
    raster.close()   

# helper function that copies a GeoTIFF and sets the nodata value to the maximum value of the data type (to avoid that a valid value conflicts with the no data value. This way, the no data type of the template raster is superseded)
def copy_and_set_nan(infile,outfile):
    with rasterio.open(infile) as src: 
        meta=src.meta
        array=src.read(1)
    max_value = np.iinfo(meta['dtype']).max
    meta['nodata']=max_value   
    meta['compress']='lzw' 
    profile=meta
    with rasterio.open(outfile, 'w', **profile) as dst:
        dst.write(array, 1)     

#################################################################################################################
if do_bufa_fbuy_etc:
    indf = gp.read_file(buildings)
    
    for targetgrid in targetgrids:
        template_source,template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize = targetgrid
        
        if not os.path.exists(surface_folder):
            os.mkdir(surface_folder)
        
        template_raster=template_source
 
        xcoo_col,ycoo_col = 'x','y'  
        raster = gdal.Open(template_raster)
        cols = raster.RasterXSize
        rows = raster.RasterYSize    
        geotransform = raster.GetGeoTransform()
        topleftX = geotransform[0]
        topleftY = geotransform[3]
        pixelWidth = int(abs(geotransform[1]))
        pixelHeight = int(abs(geotransform[5]))
        rasterrange=[[topleftX,topleftX+pixelWidth*cols],[topleftY-pixelHeight*rows,topleftY]]    
        del raster
        
        if pixelWidth != output_cellsize:         
            cols = int(cols * (pixelWidth/output_cellsize))
        if pixelHeight != output_cellsize:         
            rows = int(rows * (pixelHeight/output_cellsize))
            
        statistic=np.nansum
        bitdepth=gdal.GDT_Int32
        yearlist=list(years)
        starttime=time.time()
        indf.geometry=indf.geometry.centroid
        
        if not indf.crs==crs_grid:
            indf.geometry = indf.geometry.to_crs(crs_grid)  
            
        indf[xcoo_col]=indf.geometry.centroid.x
        indf[ycoo_col]=indf.geometry.centroid.y
        print(len(indf))
        indf = indf.drop_duplicates(subset=[xcoo_col,ycoo_col])
        print(len(indf))  

            
        indf_res = indf[indf['area']<10000] #roughly exclude greenhouses and large industrial complexes
        indf_nres = indf[indf['area']>=10000] 
        print(len(indf))    
        print(len(indf_nres))    

        ### mincoy: #####################################################################################################################
        out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
        yrdf=indf[indf[year_built_column]>0]
        yrdf = yrdf.dropna(subset=[year_built_column])
        #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
        statsvals = yrdf[year_built_column].values.astype(np.int32)  
        curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,np.nanmin,bins=[cols,rows],range=rasterrange).statistic     
        curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
        out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
        del curr_surface
        out_surface_bufa[np.logical_and(out_surface_bufa<1900,out_surface_bufa>0)]=1900
        out_file=surface_folder+os.sep+'NL_buildings_mincoy.tif'
        rasterio_export(np.rot90(out_surface_bufa),out_file,template_raster,output_cellsize,output_cellsize)
        del out_surface_bufa
        
        ### maxcoy: #####################################################################################################################
        out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
        yrdf=indf[indf[year_built_column]>0]
        yrdf = yrdf.dropna(subset=[year_built_column])
        #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
        statsvals = yrdf[year_built_column].values.astype(np.int32)  
        curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,np.nanmax,bins=[cols,rows],range=rasterrange).statistic     
        curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
        out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
        del curr_surface
        out_file=surface_folder+os.sep+'NL_buildings_maxcoy.tif'
        rasterio_export(np.rot90(out_surface_bufa),out_file,template_raster,output_cellsize,output_cellsize)
        del out_surface_bufa        
        
        ### meancoy: #####################################################################################################################
        out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
        yrdf=indf[indf[year_built_column]>0]
        yrdf = yrdf.dropna(subset=[year_built_column])
        #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
        statsvals = yrdf[year_built_column].values.astype(np.int32)  
        curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,np.nanmean,bins=[cols,rows],range=rasterrange).statistic     
        curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
        out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
        del curr_surface
        out_file=surface_folder+os.sep+'NL_buildings_meancoy.tif'
        rasterio_export(np.rot90(out_surface_bufa),out_file,template_raster,output_cellsize,output_cellsize)
        del out_surface_bufa          
        
        ### medcoy: #####################################################################################################################
        out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
        yrdf=indf[indf[year_built_column]>0]
        yrdf = yrdf.dropna(subset=[year_built_column])
        #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
        statsvals = yrdf[year_built_column].values.astype(np.int32)  
        curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,np.median,bins=[cols,rows],range=rasterrange).statistic     
        curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
        out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
        del curr_surface
        out_file=surface_folder+os.sep+'NL_buildings_medcoy.tif'
        rasterio_export(np.rot90(out_surface_bufa),out_file,template_raster,output_cellsize,output_cellsize)
        del out_surface_bufa  

        ### BUFA ############################################################

        ### rasterize the increments (ie newly built-up per time period defined by stepsize) RES ############################################
        for year in years:
            if year==1900:            
                lower_year=1
            else:
                lower_year=year-stepsize           
            yrdf = indf_res[np.logical_and(indf_res.oorspronke<=year,indf_res.oorspronke>lower_year)]
            if len(yrdf)==0:
                continue
            statistic_str='bufasum_%s_%s' %(year,lower_year)    
            out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
            target_variable='area'
            yrdf[target_variable]=yrdf[target_variable].map(float).map(np.int32)
            yrdf=yrdf[yrdf[target_variable]>0]
            yrdf = yrdf.dropna(subset=[target_variable])
            #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
            statsvals = yrdf[target_variable].values.astype(np.int32)  
            curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,statistic,bins=[cols,rows],range=rasterrange).statistic     
            curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
            out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
            del curr_surface
            print(year,'bufa res')
            rasterio_export(np.rot90(out_surface_bufa),surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_res.tif' %('bufa',statistic_str,output_cellsize),template_raster,output_cellsize,output_cellsize)
            del out_surface_bufa
        ##### now merge the increments to cumulative counts:
        for year in years:        
            if year ==1900:
                lower_year=1
            else:
                lower_year=year-stepsize
            statistic_str='bufasum_%s_%s' %(year,lower_year)        
            curr_area_incr = surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_res.tif' %('bufa',statistic_str,output_cellsize)
            statistic_str='bufasum_%s' %(year)                               
            curr_area_cum = surface_folder+os.sep+'NL_buildings_%s_%s_%s_cum_res.tif' %('bufa',statistic_str,output_cellsize)
            curr_area_incr_arr=gdal.Open(curr_area_incr).ReadAsArray()
            if year==1900:
                total_area_surface=curr_area_incr_arr.copy()
            else:
                total_area_surface=np.add(total_area_surface,curr_area_incr_arr)
                total_area_surface=total_area_surface+curr_area_incr_arr
            rasterio_export(total_area_surface,curr_area_cum,template_raster,output_cellsize,output_cellsize)
            print('cumulative %s res ' %year)
            
        ### rasterize the increments (ie newly built-up per time period defined by stepsize) NRES ############################################
        for year in years:
            if year==1900:            
                lower_year=1
            else:
                lower_year=year-stepsize           
            yrdf = indf_nres[np.logical_and(indf_nres.oorspronke<=year,indf_nres.oorspronke>lower_year)]
            if len(yrdf)==0:
                continue
            statistic_str='bufasum_%s_%s' %(year,lower_year)    
            out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
            target_variable='area'
            yrdf[target_variable]=yrdf[target_variable].map(float).map(np.int32)
            yrdf=yrdf[yrdf[target_variable]>0]
            yrdf = yrdf.dropna(subset=[target_variable])
            #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
            statsvals = yrdf[target_variable].values.astype(np.int32)  
            curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,statistic,bins=[cols,rows],range=rasterrange).statistic     
            curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
            out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
            del curr_surface
            print(year,'bufa nres')
            rasterio_export(np.rot90(out_surface_bufa),surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_nres.tif' %('bufa',statistic_str,output_cellsize),template_raster,output_cellsize,output_cellsize)
            del out_surface_bufa
        ##### now merge the increments to cumulative counts:
        for year in years:        
            if year ==1900:
                lower_year=1
            else:
                lower_year=year-stepsize
            statistic_str='bufasum_%s_%s' %(year,lower_year)        
            curr_area_incr = surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_nres.tif' %('bufa',statistic_str,output_cellsize)
            statistic_str='bufasum_%s' %(year)                               
            curr_area_cum = surface_folder+os.sep+'NL_buildings_%s_%s_%s_cum_nres.tif' %('bufa',statistic_str,output_cellsize)
            curr_area_incr_arr=gdal.Open(curr_area_incr).ReadAsArray()
            if year==1900:
                total_area_surface=curr_area_incr_arr.copy()
            else:
                total_area_surface=np.add(total_area_surface,curr_area_incr_arr)
                total_area_surface=total_area_surface+curr_area_incr_arr
            rasterio_export(total_area_surface,curr_area_cum,template_raster,output_cellsize,output_cellsize)
            print('cumulative %s nres ' %year)            



        ### BUDENS ############################################################

        ### rasterize the increments (ie newly built-up per time period defined by stepsize) RES ############################################
        for year in years:
            if year==1900:            
                lower_year=1
            else:
                lower_year=year-stepsize           
            yrdf = indf_res[np.logical_and(indf_res.oorspronke<=year,indf_res.oorspronke>lower_year)]
            if len(yrdf)==0:
                continue
            statistic_str='numbldgs_%s_%s' %(year,lower_year)    
            out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
            target_variable='numbldgs'
            yrdf['numbldgs']=1
            yrdf[target_variable]=yrdf[target_variable].map(float).map(np.int32)
            yrdf=yrdf[yrdf[target_variable]>0]
            yrdf = yrdf.dropna(subset=[target_variable])
            #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
            statsvals = yrdf[target_variable].values.astype(np.int32)  
            curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,statistic,bins=[cols,rows],range=rasterrange).statistic     
            curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
            out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
            del curr_surface
            print(year,'numbldgs res')
            rasterio_export(np.rot90(out_surface_bufa),surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_res.tif' %('numbldgs',statistic_str,output_cellsize),template_raster,output_cellsize,output_cellsize)
            del out_surface_bufa
        ##### now merge the increments to cumulative counts:
        for year in years:        
            if year ==1900:
                lower_year=1
            else:
                lower_year=year-stepsize
            statistic_str='numbldgs_%s_%s' %(year,lower_year)    
            curr_area_incr = surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_res.tif' %('numbldgs',statistic_str,output_cellsize)
            statistic_str='numbldgs_%s' %(year)                               
            curr_area_cum = surface_folder+os.sep+'NL_buildings_%s_%s_%s_cum_res.tif' %('numbldgs',statistic_str,output_cellsize)
            curr_area_incr_arr=gdal.Open(curr_area_incr).ReadAsArray()
            if year==1900:
                total_area_surface=curr_area_incr_arr.copy()
            else:
                total_area_surface=np.add(total_area_surface,curr_area_incr_arr)
                total_area_surface=total_area_surface+curr_area_incr_arr
            rasterio_export(total_area_surface,curr_area_cum,template_raster,output_cellsize,output_cellsize)
            print('cumulative numbldgs %s res ' %year)
            
        ### rasterize the increments (ie newly built-up per time period defined by stepsize) NRES ############################################
        for year in years:
            if year==1900:            
                lower_year=1
            else:
                lower_year=year-stepsize           
            yrdf = indf_nres[np.logical_and(indf_nres.oorspronke<=year,indf_nres.oorspronke>lower_year)]
            if len(yrdf)==0:
                continue
            statistic_str='numbldgs_%s_%s' %(year,lower_year)    
            out_surface_bufa =np.zeros((cols,rows),dtype=np.uint16)
            target_variable='numbldgs'
            yrdf['numbldgs']=1
            yrdf[target_variable]=yrdf[target_variable].map(float).map(np.int32)
            yrdf=yrdf[yrdf[target_variable]>0]
            yrdf = yrdf.dropna(subset=[target_variable])
            #yrdf=yrdf[[xcoo_col,ycoo_col,target_variable]]                   
            statsvals = yrdf[target_variable].values.astype(np.int32)  
            curr_surface = scipy.stats.binned_statistic_2d(yrdf[xcoo_col].values,yrdf[ycoo_col].values,statsvals,statistic,bins=[cols,rows],range=rasterrange).statistic     
            curr_surface = np.nan_to_num(curr_surface).astype(np.int32)         
            out_surface_bufa = np.add(out_surface_bufa,curr_surface)  
            del curr_surface
            print(year,'numbldgs nres')
            rasterio_export(np.rot90(out_surface_bufa),surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_nres.tif' %('numbldgs',statistic_str,output_cellsize),template_raster,output_cellsize,output_cellsize)
            del out_surface_bufa
        ##### now merge the increments to cumulative counts:
        for year in years:        
            if year ==1900:
                lower_year=1
            else:
                lower_year=year-stepsize
            statistic_str='numbldgs_%s_%s' %(year,lower_year)        
            curr_area_incr = surface_folder+os.sep+'NL_buildings_%s_%s_%s_incrementally_nres.tif' %('numbldgs',statistic_str,output_cellsize)
            statistic_str='numbldgs_%s' %(year)                               
            curr_area_cum = surface_folder+os.sep+'NL_buildings_%s_%s_%s_cum_nres.tif' %('numbldgs',statistic_str,output_cellsize)
            curr_area_incr_arr=gdal.Open(curr_area_incr).ReadAsArray()
            if year==1900:
                total_area_surface=curr_area_incr_arr.copy()
            else:
                total_area_surface=np.add(total_area_surface,curr_area_incr_arr)
                total_area_surface=total_area_surface+curr_area_incr_arr
            rasterio_export(total_area_surface,curr_area_cum,template_raster,output_cellsize,output_cellsize)
            print('cumulative numbldgs %s nres ' %year)              

if do_age_stats:
    
    ## scenarios defines the temnporal granularity of the epochs in which the maximum growth is calculated
    scenarios=[]
    scenarios.append('1900_10_2020') 
    scenarios.append('1900_20_2020') 
    scenarios.append('1900_30_2020')
    scenarios.append('1900_40_2020') 
        
    for targetgrid in targetgrids:
        template_source,template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize = targetgrid
        busurf_tif_template1 = surface_folder+os.sep+'NL_buildings_bufa_bufasum_YYYY_%s_cum_res.tif' %(output_cellsize) 
        busurf_tif_template2 = surface_folder+os.sep+'NL_buildings_bufa_bufasum_YYYY_%s_cum_nres.tif' %(output_cellsize) 
        for scenario in scenarios:
            startyr,incr,endyr = [int(x) for x in scenario.split('_')]     
            years=np.arange(startyr,endyr+1,incr)            
            
            # ########################### make max builtup change year, vector, fast, both RES and NRES ###########################
            curr_busurf_in1=busurf_tif_template1.replace('YYYY',str(years[0]))
            testarr1 = gdal.Open(curr_busurf_in1).ReadAsArray()
            curr_busurf_in2=busurf_tif_template2.replace('YYYY',str(years[0]))
            testarr2 = gdal.Open(curr_busurf_in2).ReadAsArray()  
            testarr = testarr1 + testarr2
            
            stack = np.zeros((testarr.shape[0],testarr.shape[1],len(years)),dtype=int)
            for year in years:
                d = list(years).index(year)
                
                curr_busurf_in1=busurf_tif_template1.replace('YYYY',str(year))
                currinput1 = curr_busurf_in1
                data1 = gdal.Open(currinput1).ReadAsArray()
                
                curr_busurf_in2=busurf_tif_template2.replace('YYYY',str(year))
                currinput2 = curr_busurf_in2
                data2 = gdal.Open(currinput2).ReadAsArray()                
                
                data = data1+data2
                                
                data[data==-1]=0
                data = data
                stack[:,:,d]=data
                print(year)
            yeardict = dict(zip(np.arange(len(years)),list(years)))  

            stack_expanded = np.dstack((np.zeros(data.shape),stack))
            stackdiff = np.diff(stack_expanded,axis=2)
            stackdiff[np.isnan(stackdiff)]=0
            stackdiffargmax = np.argmax(stackdiff,axis=2)
            print(stack.shape)
            print(stackdiff.shape)
            print(np.unique(stackdiffargmax))
            print(np.arange(len(years)))
            stackdiffmax = np.max(stackdiff,axis=2)            
            maxchangeyr_arr = np.vectorize(yeardict.get)(stackdiffargmax) 
            stacksum=np.nansum(stack,axis=2)            
            maxchangeyr_arr[np.logical_and(maxchangeyr_arr==1900,stacksum==0)]=0
            maxchangeyr_arr[np.logical_and(maxchangeyr_arr==1900,stacksum>0)]=1
            maxchangeyr_arr[maxchangeyr_arr==1]=1900

            
            with rasterio.open(currinput1) as src:
                ras_meta = src.profile
            outfile = surface_folder+os.sep+'NL_buildings_maxchangeyear_%s.tif' %scenario
            with rasterio.open(outfile, 'w', **ras_meta) as dst:
                dst.write(np.expand_dims(maxchangeyr_arr,0))            
            src.close()
            dst.close() 
            
            del testarr1,testarr2,testarr
            del stack, stacksum, maxchangeyr_arr              
            
            
            print(targetgrid,scenario)
          

if merge_res_nres:

    for targetgrid in targetgrids:
        template_source,template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize = targetgrid
        
        busurf_tif_template1 = surface_folder+os.sep+'NL_buildings_bufa_bufasum_YYYY_%s_cum_res.tif' %(output_cellsize) 
        busurf_tif_template2 = surface_folder+os.sep+'NL_buildings_bufa_bufasum_YYYY_%s_cum_nres.tif' %(output_cellsize) 
        for year in years:
           curr_busurf_in1=busurf_tif_template1.replace('YYYY',str(year))
           data1 = gdal.Open(curr_busurf_in1).ReadAsArray()
           curr_busurf_in2=busurf_tif_template2.replace('YYYY',str(year))
           data2 = gdal.Open(curr_busurf_in2).ReadAsArray()                
           data = data1+data2
           with rasterio.open(curr_busurf_in1) as src:
               ras_meta = src.profile
           outfile = surface_folder+os.sep+'NL_buildings_bufa_bufasum_%s_cum_total.tif' %year
           with rasterio.open(outfile, 'w', **ras_meta) as dst:
               dst.write(np.expand_dims(data,0))            
           src.close()
           dst.close()            
           print(surface_folder,crsname,year,np.nansum(data1),np.nansum(data2),np.nansum(data),np.nansum(data)-np.nansum(data2)-np.nansum(data1))
               
        busurf_tif_template1 = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_YYYY_%s_cum_res.tif' %(output_cellsize) 
        busurf_tif_template2 = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_YYYY_%s_cum_nres.tif' %(output_cellsize)    
        for year in years:
           curr_busurf_in1=busurf_tif_template1.replace('YYYY',str(year))
           data1 = gdal.Open(curr_busurf_in1).ReadAsArray()
           curr_busurf_in2=busurf_tif_template2.replace('YYYY',str(year))
           data2 = gdal.Open(curr_busurf_in2).ReadAsArray()                
           data = data1+data2
           with rasterio.open(curr_busurf_in1) as src:
               ras_meta = src.profile
           outfile = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_%s_cum_total.tif' %year
           with rasterio.open(outfile, 'w', **ras_meta) as dst:
               dst.write(np.expand_dims(data,0))            
           src.close()
           dst.close()   
           print(surface_folder,crsname,year,np.nansum(data1),np.nansum(data2),np.nansum(data),np.nansum(data)-np.nansum(data2)-np.nansum(data1))


            
                  
if prepare_data_publication:
               

    for targetgrid in targetgrids:
        template_source,template_raster,surface_folder,crs_grid,lry,lrx,ulx,uly,crsname,output_cellsize = targetgrid   

        print(surface_folder)
        
        surface_folder_out = outdir_production
        
        for key in gridname_dict.keys():
            if key in surface_folder:
                curr_filename_part=gridname_dict[key]
                break           
        for key in subdir_dict.keys():
            if key in surface_folder:
                curr_subdir=subdir_dict[key]
                break        
        if not os.path.exists(outdir_production+os.sep+curr_subdir):
            os.mkdir(outdir_production+os.sep+curr_subdir)
            
        print(outdir_production+os.sep+curr_subdir)
            
        for year in years:
            
            infile = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_%s_%s_cum_res.tif' %(year,output_cellsize) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUDENS_RES_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
        
            infile = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_%s_%s_cum_nres.tif' %(year,output_cellsize) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUDENS_NRES_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
                    
            infile = surface_folder+os.sep+'NL_buildings_bufa_bufasum_%s_%s_cum_res.tif' %(year,output_cellsize) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUFA_RES_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
            
            infile = surface_folder+os.sep+'NL_buildings_bufa_bufasum_%s_%s_cum_nres.tif' %(year,output_cellsize) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUFA_NRES_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
            
            infile = surface_folder+os.sep+'NL_buildings_numbldgs_numbldgs_%s_cum_total.tif' %(year) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUDENS_TOT_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)          
            
            infile = surface_folder+os.sep+'NL_buildings_bufa_bufasum_%s_cum_total.tif' %(year) 
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_BUFA_TOT_%s_%s.tif' %(curr_filename_part,year)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
            
            
            'NL_buildings_numbldgs_numbldgs_%s_cum_total.tif' %year
               
        infile=surface_folder+os.sep+'NL_buildings_mincoy.tif'
        outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_MINCOY_%s.tif' %(curr_filename_part)
        #shutil.copy(infile,outfile)
        copy_and_set_nan(infile,outfile)
                
        infile=surface_folder+os.sep+'NL_buildings_maxcoy.tif'
        outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_MAXCOY_%s.tif' %(curr_filename_part)
        #shutil.copy(infile,outfile)
        copy_and_set_nan(infile,outfile)
       
        infile=surface_folder+os.sep+'NL_buildings_medcoy.tif'
        outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_MEDCOY_%s.tif' %(curr_filename_part)
        #shutil.copy(infile,outfile)
        copy_and_set_nan(infile,outfile)
        
        infile=surface_folder+os.sep+'NL_buildings_meancoy.tif'
        outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_MEANCOY_%s.tif' %(curr_filename_part)
        #shutil.copy(infile,outfile)
        copy_and_set_nan(infile,outfile)

        
        for scenario in ['1900_10_2020', '1900_20_2020', '1900_30_2020', '1900_40_2020']:        
            infile = surface_folder+os.sep+'NL_buildings_maxchangeyear_%s.tif' %scenario
            outfile = outdir_production+os.sep+curr_subdir+os.sep+'HISDAC_NL_MAX_GROWTH_EPOCH_%s_%s.tif' %(curr_filename_part,scenario)
            #shutil.copy(infile,outfile)
            copy_and_set_nan(infile,outfile)
            
            
    
            
        
        
        
