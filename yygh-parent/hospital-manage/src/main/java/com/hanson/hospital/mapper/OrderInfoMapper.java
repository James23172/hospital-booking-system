package com.hanson.hospital.mapper;

import com.hanson.hospital.model.OrderInfo;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface OrderInfoMapper extends BaseMapper<OrderInfo> {
    @org.apache.ibatis.annotations.Select("SELECT number FROM order_info WHERE schedule_id = #{scheduleId} ORDER BY number DESC LIMIT 1 FOR UPDATE")
    Integer maxBookingNumber(@org.apache.ibatis.annotations.Param("scheduleId") Long scheduleId);
}
